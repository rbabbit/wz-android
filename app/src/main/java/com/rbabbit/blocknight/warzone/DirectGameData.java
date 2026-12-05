package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.os.StatFs;
import android.util.Log;
import java.io.*;
import java.nio.channels.FileLock;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import okhttp3.*;
import org.json.*;

/** Data files only. Executable JS/WASM always come from the signed APK/Play pack. */
final class DirectGameData {
  static final class Entry {
    final String path, sha256, url, mirror; final long bytes;
    Entry(JSONObject value) throws JSONException, IOException {
      path=value.getString("path");sha256=value.getString("sha256");bytes=value.getLong("bytes");
      url=value.getString("url");mirror=value.getString("mirror");
      if (!path.endsWith(".data") || path.contains("..") || path.startsWith("/") || path.contains("\\")
          || !sha256.matches("[a-f0-9]{64}") || bytes<=0 || bytes>512L*1024*1024
          || !url.equals("https://wz2100.uk/downloads/warzone/data-v1/"+sha256+".data")
          || !mirror.equals("https://downloads.sourceforge.net/project/warzone2100-andriod/game-data/v1/"+sha256+".data"))
        throw new IOException("Invalid game-data manifest");
    }
  }
  interface Progress { void update(long current,long total,String phase); }
  private static DirectGameData instance;
  static synchronized DirectGameData get(Context context) throws IOException {
    if (!BuildConfig.DIRECT_DATA_DOWNLOAD || BuildConfig.PLAY_STORE_BUILD) throw new IOException("Direct data delivery is disabled");
    if (instance==null) instance=new DirectGameData(context.getApplicationContext());return instance;
  }
  final List<Entry> entries=new ArrayList<>();
  private final Map<String,Entry> byPath=new HashMap<>();
  private final File directory;
  final long totalBytes;
  private volatile Call call;
  private final AtomicBoolean paused=new AtomicBoolean();
  private final OkHttpClient client=new OkHttpClient.Builder().connectTimeout(15,TimeUnit.SECONDS)
      .readTimeout(30,TimeUnit.SECONDS).followSslRedirects(false).build();

  private DirectGameData(Context context) throws IOException {
    directory=new File(context.getNoBackupFilesDir(),"warzone-game-data-v1");
    if (!directory.isDirectory() && !directory.mkdirs()) throw new IOException("Unable to create game-data storage");
    try (InputStream input=context.getAssets().open("direct-game-data.json")) {
      ByteArrayOutputStream bytes=new ByteArrayOutputStream();byte[] buffer=new byte[8192];int count;
      while((count=input.read(buffer))!=-1){if(bytes.size()+count>128*1024)throw new IOException("Game-data manifest too large");bytes.write(buffer,0,count);}
      JSONObject manifest=new JSONObject(bytes.toString("UTF-8"));
      if (manifest.getInt("schemaVersion")!=1) throw new IOException("Unsupported game-data manifest");
      JSONArray files=manifest.getJSONArray("files");long sum=0;
      for(int i=0;i<files.length();i++) { Entry entry=new Entry(files.getJSONObject(i));
        if(byPath.put(entry.path,entry)!=null)throw new IOException("Duplicate game-data path");entries.add(entry);sum+=entry.bytes; }
      if(entries.size()!=9)throw new IOException("Incomplete game-data manifest");totalBytes=sum;
    } catch(JSONException error) { throw new IOException("Game-data manifest unavailable",error); }
  }
  File blob(Entry e){return new File(directory,e.sha256+".data");}
  private File partial(Entry e){return new File(directory,e.sha256+".part");}
  private File proof(Entry e){return new File(directory,e.sha256+".ok");}
  private String stamp(Entry e){return e.sha256+":"+blob(e).length()+":"+blob(e).lastModified();}
  private boolean validStamp(Entry e){
    if(!blob(e).isFile() || blob(e).length()!=e.bytes)return false;
    try{return new String(Files.readAllBytes(proof(e).toPath()),java.nio.charset.StandardCharsets.UTF_8).equals(stamp(e));}catch(IOException error){return false;}
  }
  boolean ready(){for(Entry e:entries)if(!validStamp(e))return false;return true;}
  boolean contains(String path){return byPath.containsKey(path);}
  long availableBytes(){long count=0;for(Entry e:entries)count+=validStamp(e)?e.bytes:Math.min(e.bytes,partial(e).length());return count;}
  InputStream open(String path) throws IOException {
    Entry e=byPath.get(path);if(e==null || !validStamp(e))throw new IOException("Game data needs setup");
    return new FileInputStream(blob(e));
  }
  private static String hash(File file) throws IOException {
    try { MessageDigest digest=MessageDigest.getInstance("SHA-256");byte[] buffer=new byte[1024*1024];
      try(InputStream in=new FileInputStream(file)){int n;while((n=in.read(buffer))!=-1)digest.update(buffer,0,n);}
      StringBuilder s=new StringBuilder();for(byte b:digest.digest())s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();
    }catch(java.security.NoSuchAlgorithmException impossible){throw new IOException(impossible);}
  }
  private void remember(Entry e) throws IOException {
    File temp=new File(directory,e.sha256+".ok.tmp");
    try(FileOutputStream out=new FileOutputStream(temp)){out.write(stamp(e).getBytes(java.nio.charset.StandardCharsets.UTF_8));out.getFD().sync();}
    Files.move(temp.toPath(),proof(e).toPath(),StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);
  }
  void verifyLocal(Progress progress) throws IOException {
    long verified=0;
    for(Entry e:entries){
      if(!validStamp(e) && blob(e).isFile() && blob(e).length()==e.bytes && hash(blob(e)).equals(e.sha256))remember(e);
      if(validStamp(e))verified+=e.bytes;
      progress.update(verified,totalBytes,"Checking game data");
    }
  }
  void pause(){paused.set(true);Call active=call;if(active!=null)active.cancel();}
  void resume(){paused.set(false);}
  private void checkPaused() throws IOException {if(paused.get() || Thread.currentThread().isInterrupted())throw new IOException("Download paused");}

  /** Reclaim only obsolete content addressed by an earlier direct APK manifest. */
  void pruneObsolete() {
    try (RandomAccessFile lockFile=new RandomAccessFile(new File(directory,"download.lock"),"rw");
         FileLock lock=lockFile.getChannel().tryLock()) {
      if (lock==null || !ready()) return;
      Set<String> liveHashes=new HashSet<>();
      for (Entry entry:entries) liveHashes.add(entry.sha256);
      File[] obsolete=directory.listFiles((dir,name)->
          name.matches("[a-f0-9]{64}\\.(data|part|ok(?:\\.tmp)?)") && !liveHashes.contains(name.substring(0,64)));
      if (obsolete==null) return;
      for (File file:obsolete) {
        if (Files.isRegularFile(file.toPath(),java.nio.file.LinkOption.NOFOLLOW_LINKS)) Files.deleteIfExists(file.toPath());
      }
    } catch (IOException | java.nio.channels.OverlappingFileLockException retryLater) {
      Log.d("WarzoneGameData","Obsolete game data will be checked on the next startup",retryLater);
    }
  }

  void download(Progress progress) throws IOException {
    try(RandomAccessFile lockFile=new RandomAccessFile(new File(directory,"download.lock"),"rw");FileLock lock=lockFile.getChannel().tryLock()){
      if(lock==null)throw new IOException("Game-data setup is already running");
      long remaining=totalBytes-availableBytes();
      if(new StatFs(directory.getPath()).getAvailableBytes()<remaining+32L*1024*1024)throw new IOException("Not enough free storage for game data");
      long complete=0;
      for(Entry e:entries){
        checkPaused();if(validStamp(e)){complete+=e.bytes;continue;}
        IOException last=null;
        for(String url:new String[]{e.url,e.mirror}){
          try{downloadOne(e,url,complete,progress);last=null;break;}
          catch(IOException error){checkPaused();last=error;Log.w("WarzoneGameData","Data transfer stopped: "+error.getClass().getSimpleName());}
        }
        if(last!=null)throw last;
        complete+=e.bytes;
      }
    }catch(java.nio.channels.OverlappingFileLockException busy){throw new IOException("Game-data setup is already running",busy);}
    finally{call=null;}
  }
  private void downloadOne(Entry e,String url,long complete,Progress progress) throws IOException {
    File part=partial(e);if(part.length()>e.bytes)Files.delete(part.toPath());long offset=part.length();
    if(offset<e.bytes){
      Request.Builder request=new Request.Builder().url(url).header("Accept-Encoding","identity");
      if(offset>0)request.header("Range","bytes="+offset+"-");
      call=client.newCall(request.build());checkPaused();
      try(Response response=call.execute()){
        if(!response.request().url().isHttps())throw new IOException("Secure game-data connection required");
        if(response.code()==206){
          String range=response.header("Content-Range","");java.util.regex.Matcher match=java.util.regex.Pattern.compile("bytes (\\d+)-(\\d+)/(\\d+)").matcher(range);
          if(!match.matches() || Long.parseLong(match.group(1))!=offset || Long.parseLong(match.group(3))!=e.bytes
              || Long.parseLong(match.group(2))!=e.bytes-1)throw new IOException("Invalid resumed game-data response");
        }else if(response.code()==200){offset=0;}else throw new IOException("Game-data server returned "+response.code());
        if(response.body()==null)throw new IOException("Empty game-data response");
        long length=response.body().contentLength();if(length>=0 && length!=e.bytes-offset)throw new IOException("Incorrect game-data length");
        Log.i("WarzoneGameData","Download "+e.path+" status="+response.code()+" offset="+offset+" bytes="+e.bytes);
        try(RandomAccessFile out=new RandomAccessFile(part,"rw");InputStream input=response.body().byteStream()){
          out.setLength(offset);out.seek(offset);byte[] buffer=new byte[128*1024];int n;long last=0;
          while((n=input.read(buffer))!=-1){checkPaused();if(n>e.bytes-offset)throw new IOException("Game data exceeds expected size");
            out.write(buffer,0,n);offset+=n;
            long now=android.os.SystemClock.elapsedRealtime();if(now-last>=150){progress.update(complete+offset,totalBytes,"Downloading game data");last=now;}
          }
          out.getFD().sync();
        }
      }finally{call=null;}
    }
    checkPaused();progress.update(complete+e.bytes,totalBytes,"Checking downloaded data");
    if(part.length()!=e.bytes)throw new IOException("Game-data download incomplete; resume to continue");
    if(!hash(part).equals(e.sha256)){Files.deleteIfExists(part.toPath());throw new IOException("Game-data verification failed; retry the download");}
    Files.move(part.toPath(),blob(e).toPath(),StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);remember(e);
    Log.i("WarzoneGameData","Verified "+e.path+" bytes="+e.bytes);
  }
}
