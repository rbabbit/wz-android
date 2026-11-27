package com.rbabbit.blocknight.warzone;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.SharedPreferences;
import com.android.billingclient.api.*;
import com.google.android.gms.ads.AdError;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.FullScreenContentCallback;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.gms.ads.rewarded.RewardedAd;
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback;
import com.google.android.ump.ConsentInformation;
import com.google.android.ump.ConsentRequestParameters;
import com.google.android.ump.UserMessagingPlatform;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.Consumer;

/** Optional AdMob access and the non-consumable Play Supporter Pack. */
final class MapMonetisation {
    static final String PRODUCT = "warzone_supporter_pack";
    private final Activity activity;
    private final SharedPreferences preferences;
    private final Consumer<String> message;
    private final Runnable changed;
    private final BillingClient billing;
    private final ConsentInformation consent;
    private final List<Consumer<Boolean>> waiting = new ArrayList<>();
    private final Set<String> acknowledgements = new HashSet<>();
    private boolean closed, connecting, adBusy, adsInitialised, consentChecked, supporter;

    MapMonetisation(Activity activity, Consumer<String> message, Runnable changed) {
        this.activity = activity;
        this.message = message;
        this.changed = changed;
        preferences = activity.getSharedPreferences("warzone_supporter", Context.MODE_PRIVATE);
        supporter = BuildConfig.MONETISATION_ENABLED && preferences.getBoolean("owned", false);
        consent = UserMessagingPlatform.getConsentInformation(activity);
        billing = BillingClient.newBuilder(activity)
                .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
                .enableAutoServiceReconnection()
                .setListener((result, purchases) -> onUi(() -> {
                    int code = result.getResponseCode();
                    if (code == BillingClient.BillingResponseCode.OK && purchases != null) {
                        acceptPurchases(purchases, false);
                        refresh(false);
                    } else if (code == BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED) {
                        refresh(true);
                    } else if (code != BillingClient.BillingResponseCode.USER_CANCELED) {
                        message.accept("Google Play couldn’t complete the purchase.");
                    }
                })).build();
    }

    boolean ownsPack() { return supporter; }

    private void onUi(Runnable action) {
        activity.runOnUiThread(() -> { if (!closed && !activity.isFinishing()) action.run(); });
    }

    private void connect(Consumer<Boolean> callback) {
        if (!BuildConfig.MONETISATION_ENABLED || closed) return;
        if (billing.isReady()) { callback.accept(true); return; }
        waiting.add(callback);
        if (connecting) return;
        connecting = true;
        billing.startConnection(new BillingClientStateListener() {
            @Override public void onBillingSetupFinished(BillingResult result) {
                onUi(() -> finishConnection(result.getResponseCode() == BillingClient.BillingResponseCode.OK));
            }
            @Override public void onBillingServiceDisconnected() {
                onUi(() -> finishConnection(false));
            }
        });
    }

    private void finishConnection(boolean ready) {
        connecting = false;
        List<Consumer<Boolean>> callbacks = new ArrayList<>(waiting);
        waiting.clear();
        for (Consumer<Boolean> callback : callbacks) callback.accept(ready);
    }

    void refresh(boolean explicit) {
        connect(ready -> {
            if (!ready) {
                if (explicit) message.accept("Google Play Billing is unavailable.");
                return;
            }
            billing.queryPurchasesAsync(QueryPurchasesParams.newBuilder()
                    .setProductType(BillingClient.ProductType.INAPP).build(), (result, purchases) -> onUi(() -> {
                if (result.getResponseCode() == BillingClient.BillingResponseCode.OK) {
                    boolean pending = acceptPurchases(purchases, true);
                    if (explicit) message.accept(supporter ? "Supporter Pack restored."
                            : pending ? "Your payment is pending." : "No Supporter Pack purchase found.");
                } else if (explicit) message.accept("Couldn’t check purchases. Try again with Google Play online.");
            }));
        });
    }

    private boolean acceptPurchases(List<Purchase> purchases, boolean authoritative) {
        boolean owned = false, pending = false;
        for (Purchase purchase : purchases) {
            if (!purchase.getProducts().contains(PRODUCT)) continue;
            if (purchase.getPurchaseState() == Purchase.PurchaseState.PENDING) {
                pending = true;
                continue;
            }
            if (purchase.getPurchaseState() != Purchase.PurchaseState.PURCHASED) continue;
            owned = true;
            String token = purchase.getPurchaseToken();
            if (!purchase.isAcknowledged() && acknowledgements.add(token)) {
                billing.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(token).build(),
                        result -> onUi(() -> acknowledgements.remove(token)));
            }
        }
        if ((owned || authoritative) && supporter != owned) {
            supporter = owned;
            preferences.edit().putBoolean("owned", owned).apply();
            changed.run();
        }
        return pending;
    }

    void showOffer(Runnable claimDaily) {
        if (supporter) {
            new AlertDialog.Builder(activity).setTitle("Supporter Pack")
                    .setMessage("All covered maps are unlocked and ad-free. Claim 450 Krystals once per day. The day resets at midnight UTC.")
                    .setPositiveButton("Claim 450 Krystals", (dialog, which) -> claimDaily.run())
                    .setNegativeButton("Close", null).show();
            return;
        }
        connect(ready -> {
            if (!ready) {
                showUnavailable();
                return;
            }
            QueryProductDetailsParams.Product request = QueryProductDetailsParams.Product.newBuilder()
                    .setProductId(PRODUCT).setProductType(BillingClient.ProductType.INAPP).build();
            billing.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder()
                    .setProductList(List.of(request)).build(), (result, details) -> onUi(() -> {
                if (result.getResponseCode() != BillingClient.BillingResponseCode.OK
                        || details.getProductDetailsList().isEmpty()) {
                    showUnavailable();
                    return;
                }
                ProductDetails product = details.getProductDetailsList().get(0);
                ProductDetails.OneTimePurchaseOfferDetails offer = product.getOneTimePurchaseOfferDetails();
                if (offer == null) { showUnavailable(); return; }
                AlertDialog.Builder dialog = new AlertDialog.Builder(activity)
                        .setTitle("Supporter Pack")
                        .setMessage("Pay once to unlock Towers, FFA, Challenge and community maps without ads, and claim 450 Krystals daily.")
                        .setPositiveButton("Buy · " + offer.getFormattedPrice(), (d, which) -> purchase(product, offer))
                        .setNeutralButton("Restore purchases", (d, which) -> refresh(true))
                        .setNegativeButton("Close", null);
                dialog.show();
            }));
        });
    }

    private void showUnavailable() {
        new AlertDialog.Builder(activity).setTitle("Supporter Pack")
                .setMessage("Google Play hasn’t supplied a price for this pack. You can try restoring an existing purchase.")
                .setPositiveButton("Restore purchases", (d, which) -> refresh(true))
                .setNegativeButton("Close", null).show();
    }

    private void purchase(ProductDetails product, ProductDetails.OneTimePurchaseOfferDetails offer) {
        BillingFlowParams.ProductDetailsParams.Builder item = BillingFlowParams.ProductDetailsParams.newBuilder()
                .setProductDetails(product);
        String token = offer.getOfferToken();
        if (token != null && !token.isEmpty()) item.setOfferToken(token);
        BillingResult result = billing.launchBillingFlow(activity,
                BillingFlowParams.newBuilder().setProductDetailsParamsList(List.of(item.build())).build());
        if (result.getResponseCode() == BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED) refresh(true);
        else if (result.getResponseCode() != BillingClient.BillingResponseCode.OK)
            message.accept("Google Play couldn’t open the purchase screen.");
    }

    void watch(Runnable earned) {
        if (!BuildConfig.MONETISATION_ENABLED || supporter || adBusy || closed) return;
        adBusy = true;
        android.util.Log.i("MapAds", "Request " + (BuildConfig.MONETISATION_TEST ? "Google demo" : "live"));
        // Demo units have no publisher UMP dashboard. Never bypass live consent.
        if (BuildConfig.MONETISATION_TEST) { loadAd(earned); return; }
        if (consentChecked && consent.canRequestAds()) { loadAd(earned); return; }
        consent.requestConsentInfoUpdate(activity, new ConsentRequestParameters.Builder().build(),
                () -> UserMessagingPlatform.loadAndShowConsentFormIfRequired(activity,
                        error -> onUi(() -> afterConsent(earned))),
                error -> onUi(() -> afterConsent(earned)));
    }

    private void afterConsent(Runnable earned) {
        consentChecked = true;
        if (consent.canRequestAds()) loadAd(earned);
        else {
            adBusy = false;
            message.accept("An ad isn’t available. Your unlocked maps are still playable.");
        }
    }

    boolean needsPrivacyOptions() {
        return consent.getPrivacyOptionsRequirementStatus() == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED;
    }

    void privacyOptions() {
        if (needsPrivacyOptions())
            UserMessagingPlatform.showPrivacyOptionsForm(activity, error -> onUi(() -> {
                if (error != null) message.accept("Privacy options couldn’t open.");
            }));
        else message.accept("No ad privacy options are currently required.");
    }

    private void loadAd(Runnable earned) {
        if (supporter) { adBusy = false; return; }
        if (!adsInitialised) {
            MobileAds.initialize(activity);
            adsInitialised = true;
        }
        RewardedAd.load(activity, BuildConfig.REWARDED_AD_UNIT, new AdRequest.Builder().build(),
                new RewardedAdLoadCallback() {
                    @Override public void onAdFailedToLoad(LoadAdError error) {
                        android.util.Log.i("MapAds", "Load failed " + error.getCode() + " " + error.getDomain());
                        onUi(() -> {
                            adBusy = false;
                            message.accept("No ad available right now. Try again later.");
                        });
                    }
                    @Override public void onAdLoaded(RewardedAd ad) {
                        onUi(() -> {
                            if (supporter || (!BuildConfig.MONETISATION_TEST && !consent.canRequestAds())) { adBusy = false; return; }
                            android.util.Log.i("MapAds", "Loaded");
                            ad.setFullScreenContentCallback(new FullScreenContentCallback() {
                                @Override public void onAdDismissedFullScreenContent() {
                                    android.util.Log.i("MapAds", "Dismissed");
                                    onUi(() -> adBusy = false);
                                }
                                @Override public void onAdFailedToShowFullScreenContent(AdError error) {
                                    android.util.Log.i("MapAds", "Show failed " + error.getCode());
                                    onUi(() -> {
                                        adBusy = false;
                                        message.accept("The ad couldn’t open. Try again later.");
                                    });
                                }
                            });
                            ad.show(activity, reward -> onUi(() -> {
                                android.util.Log.i("MapAds", "Reward earned");
                                earned.run();
                            }));
                        });
                    }
                });
    }

    void close() {
        closed = true;
        waiting.clear();
        billing.endConnection();
    }
}
