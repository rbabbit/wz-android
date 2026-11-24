plugins {
    id("com.android.asset-pack")
}

assetPack {
    packName.set("warzone_data")
    dynamicDelivery {
        deliveryType.set("install-time")
    }
}
