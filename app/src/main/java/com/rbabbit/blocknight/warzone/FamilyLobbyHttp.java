package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.net.ConnectivityManager;
import android.net.Network;
import android.util.Log;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.Inet4Address;
import java.net.Inet6Address;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Proxy;
import java.net.URI;
import java.net.UnknownHostException;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.Set;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Future;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import okhttp3.Call;
import okhttp3.ConnectionPool;
import okhttp3.EventListener;
import okhttp3.MediaType;
import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.RequestBody;
import okhttp3.Response;
import org.json.JSONException;
import org.json.JSONObject;

/** Rare, native-requested empty-details fallback; normal lobby traffic stays on Cronet. */
final class FamilyLobbyHttp implements AutoCloseable {
  interface Callback { void complete(int status, String headers, byte[] body, String error); }
  private static final String TAG = "WarzoneMultiplayer";
  private final ConnectivityManager connectivity;
  private final Set<Handle> active = ConcurrentHashMap.newKeySet();
  private final ThreadPoolExecutor io = new ThreadPoolExecutor(2, 2, 20, TimeUnit.SECONDS,
      new ArrayBlockingQueue<>(8), r -> new Thread(r, "pc-lobby-family"), new ThreadPoolExecutor.AbortPolicy());
  private final AtomicBoolean closed = new AtomicBoolean();
  private final ConnectivityManager.NetworkCallback networks = new ConnectivityManager.NetworkCallback() {
    @Override public void onLost(Network network) {
      for (Handle handle : active) if (handle.network.equals(network))
        handle.fail("Lobby network changed during family lookup");
    }
  };

  FamilyLobbyHttp(Context context) throws IOException {
    connectivity = context.getSystemService(ConnectivityManager.class);
    if (connectivity == null) throw new IOException("Active lobby network unavailable");
    try { connectivity.registerDefaultNetworkCallback(networks); }
    catch (RuntimeException error) { throw new IOException("Unable to observe lobby network", error); }
    io.allowCoreThreadTimeOut(true);
  }

  Handle start(URI url, JSONObject headers, byte[] body, int family, long remainingMs, Callback callback)
      throws IOException, JSONException {
    if (closed.get()) throw new IOException("Lobby transport closed");
    Network network = connectivity.getActiveNetwork();
    if (network == null) throw new IOException("No active network for lobby lookup");
    Handle handle = new Handle(network, family, callback);
    // A distinct pool prevents an IPv4/IPv6 or old-network socket from being reused.
    OkHttpClient client = new OkHttpClient.Builder().connectionPool(handle.pool)
        .socketFactory(network.getSocketFactory()).proxy(Proxy.NO_PROXY)
        .dns(host -> {
          if (!LobbyHttpPolicy.HOST.equalsIgnoreCase(host)) throw new UnknownHostException("Unsupported lobby host");
          if (handle.finished.get() || !network.equals(connectivity.getActiveNetwork()))
            throw new UnknownHostException("Lobby network changed");
          ArrayList<InetAddress> addresses = new ArrayList<>();
          for (InetAddress address : network.getAllByName(host))
            if (family == 4 && address instanceof Inet4Address || family == 6 && address instanceof Inet6Address)
              addresses.add(address);
          Log.i(TAG, "Lobby family DNS ip" + family + " count=" + addresses.size() + " network=" + network.getNetworkHandle());
          if (addresses.isEmpty()) throw new UnknownHostException("No IPv" + family + " lobby address on active network");
          return addresses;
        })
        .retryOnConnectionFailure(false).fastFallback(false).followRedirects(false).followSslRedirects(false)
        .callTimeout(remainingMs, TimeUnit.MILLISECONDS)
        .connectTimeout(Math.min(10_000, remainingMs), TimeUnit.MILLISECONDS)
        .readTimeout(remainingMs, TimeUnit.MILLISECONDS).writeTimeout(remainingMs, TimeUnit.MILLISECONDS)
        .eventListener(new EventListener() {
          @Override public void connectStart(Call call, InetSocketAddress address, Proxy proxy) {
            Log.i(TAG, "Lobby family connect ip" + family + " address=" + address.getAddress().getHostAddress()
                + " network=" + network.getNetworkHandle());
          }
        }).build();
    Request.Builder request = new Request.Builder().url(url.toString()).header("User-Agent", LobbyHttpPolicy.USER_AGENT);
    String contentType = null;
    for (Iterator<String> names = headers.keys(); names.hasNext();) {
      String name = names.next(), value = headers.getString(name);
      if (LobbyHttpPolicy.forwardedHeader(name, value)) request.header(name, value);
      if (name.equalsIgnoreCase("Content-Type")) contentType = value;
    }
    if (contentType == null) throw new IOException("Lobby upload requires Content-Type");
    request.post(RequestBody.create(body, MediaType.get(contentType)));
    handle.call = client.newCall(request.build());
    active.add(handle);
    try {
      handle.task = io.submit(() -> {
        try {
          if (closed.get() || handle.finished.get()) return;
          if (!network.equals(connectivity.getActiveNetwork())) throw new IOException("Lobby network changed");
          try (Response response = handle.call.execute()) {
            JSONObject responseHeaders = new JSONObject();
            for (String name : response.headers().names())
              responseHeaders.put(name, String.join(", ", response.headers().values(name)));
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            if (response.body() != null) try (InputStream input = response.body().byteStream()) {
              byte[] buffer = new byte[16 * 1024]; int count;
              while ((count = input.read(buffer)) != -1) {
                if (handle.finished.get()) return;
                if (count > LobbyHttpPolicy.MAX_BYTES - bytes.size()) throw new IOException("Lobby response exceeds size limit");
                bytes.write(buffer, 0, count);
              }
            }
            handle.finish(response.code(), responseHeaders.toString(), bytes.toByteArray(), "");
          }
        } catch (IOException | JSONException | RuntimeException error) {
          // No raw response, attestation or token is included in logs/errors.
          handle.fail("IPv" + family + " lobby lookup failed: " + error.getClass().getSimpleName());
        } finally { active.remove(handle); handle.pool.evictAll(); }
      });
    } catch (RuntimeException error) {
      active.remove(handle); handle.cancel(); throw new IOException("Lobby family lookup busy", error);
    }
    if (closed.get()) handle.cancel();
    return handle;
  }

  final class Handle {
    final Network network;
    final int family;
    final Callback callback;
    final ConnectionPool pool = new ConnectionPool(0, 1, TimeUnit.SECONDS);
    final AtomicBoolean finished = new AtomicBoolean();
    volatile Call call;
    volatile Future<?> task;
    Handle(Network network, int family, Callback callback) { this.network = network; this.family = family; this.callback = callback; }
    void finish(int status, String headers, byte[] body, String error) {
      if (finished.compareAndSet(false, true)) callback.complete(status, headers, body, error);
    }
    void fail(String error) { finish(0, "{}", new byte[0], error); cancelTransport(); }
    void cancel() { finished.set(true); cancelTransport(); }
    private void cancelTransport() {
      if (call != null) call.cancel();
      if (task != null) task.cancel(true);
      active.remove(this); pool.evictAll();
    }
  }

  @Override public void close() {
    if (!closed.compareAndSet(false, true)) return;
    connectivity.unregisterNetworkCallback(networks);
    for (Handle handle : active) handle.cancel();
    io.shutdownNow();
  }
}
