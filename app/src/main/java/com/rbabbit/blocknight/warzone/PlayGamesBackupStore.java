package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.ContextWrapper;
import android.content.SharedPreferences;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipInputStream;
import java.util.zip.ZipOutputStream;
import org.json.JSONArray;
import org.json.JSONObject;

/** Explicit single-player snapshots. No account credentials or device settings enter this archive. */
final class PlayGamesBackupStore {
    private static final Object RESTORE_LOCK = new Object();
    private static final int RETAINED_RECOVERY_COPIES = 2;
    private static final String RECOVERY_FILENAME = "before-restore-[0-9]+-[a-f0-9-]{36}\\.zip";
    private static final int CLOUD_LIMIT = 3 * 1024 * 1024;
    private static final int EXPANDED_LIMIT = 64 * 1024 * 1024;
    private static final int ENTRY_LIMIT = 34 * 1024 * 1024, ENTRY_COUNT = 512;
    private static final String FORMAT = "warzone-single-player-backup", WALLET = "prefs/towers_rewards.json";
    private static final String BLUEPRINTS = "prefs/tank_blueprints.json";
    private static final String QUICK_GAME = "prefs/quick_towers_progress.txt";
    private static final String LOCAL_PROGRESS = "prefs/local_progress_v1.json";
    private static final String ACHIEVEMENTS = "prefs/play_games_progress.json";
    private static final int BLUEPRINT_BYTES = BlueprintStore.MAX_DOCUMENT * 3;
    private static final List<String> MODES = Arrays.asList("towers", "campaign", "ffa", "survival", "challenge", "quick");
    private final Context context;
    private final File root, backups, journal;
    private final SharedPreferences rewards;
    private final BlueprintStore blueprints;
    private final QuickTowersProgress quickGameProgress;
    private final PlayGamesProgressStore achievements;

    PlayGamesBackupStore(Context context) {
        this.context = context.getApplicationContext();
        root = this.context.getFilesDir();
        backups = new File(root, "play-games-backups");
        journal = new File(backups, "restore-pending.json");
        rewards = this.context.getSharedPreferences("towers_rewards", Context.MODE_PRIVATE);
        blueprints = new BlueprintStore(this.context);
        quickGameProgress = new QuickTowersProgress(this.context);
        achievements = new PlayGamesProgressStore(this.context);
    }

    byte[] exportBackup(boolean includeFiles, String owner) throws Exception {
        synchronized (RESTORE_LOCK) {
            recoverPendingRestore();
            Map<String, byte[]> entries = collect(includeFiles, owner);
            File stage = stage(entries);
            try { validate(entries, stage); return encode(entries, true); }
            finally { discardStage(stage); }
        }
    }

    /** Add cloud saves and maps without replacing files already present on this device. */
    boolean importBackup(byte[] archive, String owner, java.util.function.BooleanSupplier stillAllowed) throws Exception {
        synchronized (RESTORE_LOCK) {
            try { return restoreBackup(archive, owner, stillAllowed); }
            finally { pruneRecoveryCopies(); }
        }
    }

    private boolean restoreBackup(byte[] archive, String owner, java.util.function.BooleanSupplier stillAllowed) throws Exception {
        requireAllowed(stillAllowed);
        recoverPendingRestore();
        Map<String, byte[]> incoming = decode(archive, true);
        filterRetiredSaves(incoming);
        File stage = stage(incoming, stillAllowed), previousStage = null;
        try {
            validate(incoming, stage, stillAllowed);
            requireAllowed(stillAllowed);
            Map<String, byte[]> previous = collect(false, incoming.containsKey(ACHIEVEMENTS) ? owner : null);
            if (incoming.containsKey(ACHIEVEMENTS)) {
                JSONObject merged = achievements.mergeBackupAccount(owner,
                        json(incoming.get(ACHIEVEMENTS)), json(previous.get(ACHIEVEMENTS)));
                incoming.put(ACHIEVEMENTS, jsonBytes(merged));
            }
            if (incoming.containsKey(QUICK_GAME) && quickGameLevel(incoming) < quickGameLevel(previous)) {
                incoming.put(QUICK_GAME, previous.get(QUICK_GAME));
            }
            mergeLocalProgress(incoming, previous);
            mergeBlueprints(incoming, previous);
            boolean preserveWallet = !Arrays.equals(previous.get(WALLET), incoming.get(WALLET)) && hasRewardSaves();
            if (preserveWallet) {
                incoming.remove(WALLET);
                incoming.keySet().removeIf(PlayGamesBackupStore::isRewardSave);
            }
            JSONArray newFiles = new JSONArray();
            for (java.util.Iterator<String> names = incoming.keySet().iterator(); names.hasNext();) {
                String path = names.next();
                if (!path.startsWith("files/")) continue;
                String name = path.substring(6);
                File file = target(name);
                if (Files.exists(file.toPath(), LinkOption.NOFOLLOW_LINKS)) {
                    requireRegular(file);
                    if (name.startsWith("downloaded-maps/") && name.endsWith(".wz")
                            && !Arrays.equals(incoming.get(path), read(file, ENTRY_LIMIT))) {
                        throw new IOException("An installed map with the same identity differs from the cloud copy.");
                    }
                    names.remove();
                } else newFiles.put(name);
            }
            previousStage = stage(previous, stillAllowed);
            File retained = new File(backups, "before-restore-" + System.currentTimeMillis() + "-" + UUID.randomUUID() + ".zip");
            write(retained, encode(previous, false));
            requireAllowed(stillAllowed);
            File pending = new File(backups, "restore-pending.tmp");
            write(pending, jsonBytes(new JSONObject().put("backup", retained.getName()).put("newFiles", newFiles)));
            move(pending, journal);
            try {
                requireAllowed(stillAllowed);
                apply(incoming, stage, false, stillAllowed);
                requireAllowed(stillAllowed);
                Files.delete(journal.toPath());
            } catch (Exception error) {
                try { rollback(previous, previousStage, newFiles); Files.deleteIfExists(journal.toPath()); }
                catch (Exception rollback) { error.addSuppressed(rollback); }
                throw new IOException("Cloud restore failed. The original device backup is retained for recovery.", error);
            }
            return preserveWallet;
        } finally { discardStage(stage); if (previousStage != null) discardStage(previousStage); }
    }

    synchronized String describeBackup(byte[] archive) throws Exception {
        Map<String, byte[]> entries = decode(archive, true);
        filterRetiredSaves(entries);
        int saves = 0, maps = 0;
        for (String path : entries.keySet()) {
            if (path.contains("-saved-games/")) saves++;
            if (path.endsWith(".entry.json")) maps++;
        }
        byte[] designs = entries.get(BLUEPRINTS);
        String library = designs == null ? "" :
            " · " + BlueprintStore.parse(new String(designs, StandardCharsets.UTF_8)).length() + " blueprints";
        String quickGame = entries.containsKey(QUICK_GAME)
            ? " · " + quickGameLevel(entries) + " Quick Game levels cleared" : "";
        String gameFiles = saves == 0 && maps == 0 ? "Progress only" : saves + " saved games · " + maps + " downloaded maps";
        String history = entries.containsKey(ACHIEVEMENTS) ? " · achievement history" : "";
        return gameFiles + library + quickGame + " · Crystals and progress" + history;
    }

    /** Recover an interrupted replacement before the caller opens a battle or reads the wallet. */
    void recoverPendingRestore() throws Exception {
        synchronized (RESTORE_LOCK) {
            ensureBackups();
            if (recoveryPending()) {
                requireRegular(journal);
                JSONObject pending = json(read(journal, 128 * 1024));
                String name = pending.getString("backup");
                if (!name.matches(RECOVERY_FILENAME)) throw new IOException("Invalid local restore recovery record.");
                File retained = new File(backups, name);
                Map<String, byte[]> previous = decode(read(retained, EXPANDED_LIMIT + 1024 * 1024), false);
                File stage = stage(previous);
                try { rollback(previous, stage, pending.optJSONArray("newFiles")); Files.delete(journal.toPath()); }
                finally { discardStage(stage); }
            }
            pruneRecoveryCopies();
        }
    }

    boolean recoveryPending() {
        synchronized (RESTORE_LOCK) {
            return !Files.notExists(journal.toPath(), LinkOption.NOFOLLOW_LINKS);
        }
    }

    // Hold RESTORE_LOCK so another activity cannot create a journal after this check.
    private void pruneRecoveryCopies() {
        if (recoveryPending() || !Files.isDirectory(backups.toPath(), LinkOption.NOFOLLOW_LINKS)) return;
        File[] files = backups.listFiles((directory, name) -> name.matches(RECOVERY_FILENAME));
        if (files == null) return;
        List<File> copies = new ArrayList<>();
        for (File file : files) {
            if (Files.isRegularFile(file.toPath(), LinkOption.NOFOLLOW_LINKS)) copies.add(file);
        }
        copies.sort(Comparator.comparingLong(File::lastModified).thenComparing(File::getName).reversed());
        for (int i = RETAINED_RECOVERY_COPIES; i < copies.size(); i++) {
            try { Files.deleteIfExists(copies.get(i).toPath()); }
            catch (IOException ignored) { /* Retain inaccessible copies and retry next time. */ }
        }
    }

    private Map<String, byte[]> collect(boolean includeFiles, String owner) throws Exception {
        Map<String, byte[]> entries = new LinkedHashMap<>();
        long size = 0;
        for (String name : includeFiles ? ownedFiles() : Collections.<String>emptyList()) {
            File file = target(name);
            if (isRetiredSave("files/" + name, file)) continue;
            if (file.length() > EXPANDED_LIMIT - size) throw tooLarge();
            byte[] data = read(file, (int)Math.min(ENTRY_LIMIT, EXPANDED_LIMIT - size));
            size += data.length; entries.put("files/" + name, data);
        }
        if (owner != null && !owner.isEmpty()) entries.put(ACHIEVEMENTS, jsonBytes(achievements.backupAccount(owner)));
        JSONObject wallet = new JSONObject().put("ledger_v1", rewards.contains("ledger_v1") ? rewards.getString("ledger_v1", null) : JSONObject.NULL);
        entries.put(WALLET, wallet.toString().getBytes(StandardCharsets.UTF_8));
        entries.put(BLUEPRINTS, blueprints.load().getBytes(StandardCharsets.UTF_8));
        entries.put(QUICK_GAME, Integer.toString(quickGameProgress.completedLevel()).getBytes(StandardCharsets.UTF_8));
        JSONObject progress = new JSONObject().put("mazeCompleted", context.getSharedPreferences("maze_escort_campaign", Context.MODE_PRIVATE).getInt("completed", 0));
        JSONObject records = new JSONObject();
        for (Map.Entry<String, ?> item : context.getSharedPreferences("warzone_map_records", Context.MODE_PRIVATE).getAll().entrySet()) {
            Object value = item.getValue();
            String type = value instanceof Integer ? "int" : value instanceof Long ? "long"
                : value instanceof Boolean ? "boolean" : value instanceof String ? "string" : "";
            if (type.isEmpty()) throw new IOException("Unsupported map progress value.");
            records.put(item.getKey(), new JSONObject().put("type", type).put("value", value));
        }
        entries.put(LOCAL_PROGRESS, progress.put("records", records).toString().getBytes(StandardCharsets.UTF_8));
        checkBounds(entries);
        return entries;
    }

    private List<String> ownedFiles() throws Exception {
        List<String> names = new ArrayList<>();
        for (String mode : MODES) {
            File folder = target(mode + "-saved-games");
            if (!Files.exists(folder.toPath(), LinkOption.NOFOLLOW_LINKS)) continue;
            requireDirectory(folder);
            File[] files = folder.listFiles();
            if (files == null) throw new IOException("Local saved games could not be read.");
            for (File file : files) if (file.getName().matches("wt_[a-f0-9]{32}\\.zip")) {
                requireRegular(file); names.add(mode + "-saved-games/" + file.getName());
            }
        }
        File maps = target("downloaded-maps");
        if (Files.exists(maps.toPath(), LinkOption.NOFOLLOW_LINKS)) {
            requireDirectory(maps);
            File[] files = maps.listFiles();
            if (files == null) throw new IOException("Installed maps could not be read.");
            for (File file : files) if (file.getName().matches("(?:download-[a-f0-9]{64}\\.wz|[a-f0-9]{64}\\.entry\\.json)")) {
                requireRegular(file); names.add("downloaded-maps/" + file.getName());
            }
        }
        Collections.sort(names);
        if (names.size() >= ENTRY_COUNT) throw new IOException("The local backup contains too many saved files.");
        return names;
    }

    private static boolean isRewardSave(String name) {
        return name.startsWith("files/towers-saved-games/") || name.startsWith("files/survival-saved-games/")
                || name.startsWith("files/challenge-saved-games/");
    }

    private boolean hasRewardSaves() throws Exception {
        for (String mode : Arrays.asList("towers", "survival", "challenge")) {
            File folder = target(mode + "-saved-games");
            if (!Files.exists(folder.toPath(), LinkOption.NOFOLLOW_LINKS)) continue;
            String[] names = folder.list((directory, name) -> name.matches("wt_[a-f0-9]{32}\\.zip"));
            if (names == null) throw new IOException("Local reward-backed saves could not be read.");
            if (names.length > 0) return true;
        }
        return false;
    }

    private static boolean retiredIdentity(byte[] metadata) throws Exception {
        JSONObject save = json(metadata);
        String id = save.optString("mapId"), level = save.optString("nativeLevel");
        return "ffa".equals(save.optString("mode"))
                && ("world-warzone".equals(id) && "WORLD-WARZONE-158".equals(level)
                || "world-impossible".equals(id) && "WORLD-IMPOSSIBLE-190".equals(level));
    }

    private static boolean isRetiredSave(String path, File file) throws Exception {
        if (!path.startsWith("files/ffa-saved-games/")) return false;
        try (ZipFile zip = new ZipFile(file)) {
            ZipEntry metadata = zip.getEntry("metadata.json");
            if (metadata == null) return false;
            try (InputStream input = zip.getInputStream(metadata)) { return retiredIdentity(read(input, 65536)); }
        }
    }

    private static void filterRetiredSaves(Map<String, byte[]> entries) throws Exception {
        for (java.util.Iterator<Map.Entry<String, byte[]>> files = entries.entrySet().iterator(); files.hasNext();) {
            Map.Entry<String, byte[]> file = files.next();
            if (!file.getKey().startsWith("files/ffa-saved-games/")) continue;
            // SaveGameStore always writes metadata first. Validate all other saves normally.
            try (ZipInputStream zip = new ZipInputStream(new ByteArrayInputStream(file.getValue()))) {
                ZipEntry entry = zip.getNextEntry();
                if (entry != null && "metadata.json".equals(entry.getName()) && retiredIdentity(read(zip, 65536))) files.remove();
            }
        }
    }

    private static void mergeBlueprints(Map<String, byte[]> incoming, Map<String, byte[]> previous) throws Exception {
        if (incoming.containsKey(BLUEPRINTS)) {
            String merged = BlueprintStore.mergeBackup(new String(previous.get(BLUEPRINTS), StandardCharsets.UTF_8),
                    new String(incoming.get(BLUEPRINTS), StandardCharsets.UTF_8));
            incoming.put(BLUEPRINTS, merged.getBytes(StandardCharsets.UTF_8));
        }
    }

    private static void mergeLocalProgress(Map<String, byte[]> incoming, Map<String, byte[]> previous) throws Exception {
        if (!incoming.containsKey(LOCAL_PROGRESS)) return;
        JSONObject local = localProgress(previous), cloud = localProgress(incoming);
        JSONObject records = local.getJSONObject("records"), additions = cloud.getJSONObject("records");
        for (java.util.Iterator<String> keys = additions.keys(); keys.hasNext();) {
            String key = keys.next();
            JSONObject candidate = additions.getJSONObject(key), existing = records.optJSONObject(key);
            if (existing == null || preferredRecord(key, candidate, existing)) records.put(key, candidate);
        }
        local.put("mazeCompleted", Math.max(local.getInt("mazeCompleted"), cloud.getInt("mazeCompleted")));
        incoming.put(LOCAL_PROGRESS, jsonBytes(local));
        localProgress(incoming);
    }

    private static boolean preferredRecord(String key, JSONObject candidate, JSONObject existing) throws Exception {
        String type = candidate.getString("type");
        if (!type.equals(existing.getString("type"))) return false;
        switch (type) {
            case "boolean": return candidate.getBoolean("value") && !existing.getBoolean("value");
            case "string": return key.endsWith(".adDay") && candidate.getString("value").compareTo(existing.getString("value")) > 0;
            case "int": return candidate.getInt("value") > existing.getInt("value");
            case "long":
                long value = candidate.getLong("value"), current = existing.getLong("value");
                if (key.endsWith(".bestMs") && !key.startsWith("survival."))
                    return value > 0 && (current == 0 || value < current);
                return value > current;
            default: return false;
        }
    }

    private static byte[] jsonBytes(JSONObject value) {
        return value.toString().getBytes(StandardCharsets.UTF_8);
    }

    private static JSONObject json(byte[] value) throws Exception {
        return new JSONObject(new String(value, StandardCharsets.UTF_8));
    }

    private void validate(Map<String, byte[]> entries, File stage) throws Exception {
        validate(entries, stage, () -> true);
    }

    private void validate(Map<String, byte[]> entries, File stage, java.util.function.BooleanSupplier stillAllowed) throws Exception {
        requireAllowed(stillAllowed);
        JSONObject wallet = new JSONObject(new String(entries.get(WALLET), StandardCharsets.UTF_8));
        if (wallet.length() != 1 || !wallet.has("ledger_v1")) throw new IOException("The backup wallet is incomplete.");
        if (!wallet.isNull("ledger_v1")) RewardStore.validateBackup(wallet.getString("ledger_v1"));
        if (entries.containsKey(BLUEPRINTS))
            BlueprintStore.parse(new String(entries.get(BLUEPRINTS), StandardCharsets.UTF_8));
        Context staged = new ContextWrapper(context) {
            @Override public File getFilesDir() { return stage; }
            @Override public Context getApplicationContext() { return this; }
        };
        MapsStore maps = new MapsStore(staged);
        Map<String, FfaMapCatalog.MapInfo> validationMaps = new LinkedHashMap<>();
        for (String path : entries.keySet()) if (path.startsWith("files/downloaded-maps/")) {
            requireAllowed(stillAllowed);
            String name = path.substring("files/downloaded-maps/".length());
            String hash = name.endsWith(".entry.json") ? name.substring(0, 64) : name.substring(9, 73);
            if (!entries.containsKey("files/downloaded-maps/" + hash + ".entry.json")
                    || !entries.containsKey("files/downloaded-maps/download-" + hash + ".wz"))
                throw new IOException("A downloaded map is missing its installation files. The local game has not been changed.");
            if (name.endsWith(".entry.json")) {
                FfaMapCatalog.MapInfo info = new FfaMapCatalog.MapInfo(maps.installBundle("download-" + hash).getJSONObject("map"));
                validationMaps.put(info.id, info);
            }
        }
        FfaMapCatalog.validateWithBackupMaps(validationMaps, () -> {
            for (String path : entries.keySet()) for (String mode : MODES) {
                String prefix = "files/" + mode + "-saved-games/";
                if (!path.startsWith(prefix)) continue;
                requireAllowed(stillAllowed);
                String id = path.substring(prefix.length(), path.length() - 4);
                new SaveGameStore(staged, mode).load(id);
            }
        });
        requireAllowed(stillAllowed);
    }

    private byte[] encode(Map<String, byte[]> entries, boolean cloud) throws Exception {
        checkBounds(entries);
        JSONObject files = new JSONObject();
        for (Map.Entry<String, byte[]> entry : entries.entrySet()) files.put(entry.getKey(), new JSONObject().put("bytes", entry.getValue().length).put("sha256", hash(entry.getValue())));
        JSONObject manifest = new JSONObject().put("format", FORMAT).put("schema", 1).put("appId", context.getPackageName())
                .put("appVersion", BuildConfig.VERSION_CODE).put("createdAt", System.currentTimeMillis()).put("files", files);
        ByteArrayOutputStream output = new ByteArrayOutputStream();
        try (ZipOutputStream zip = new ZipOutputStream(output)) {
            put(zip, "manifest.json", manifest.toString().getBytes(StandardCharsets.UTF_8));
            for (Map.Entry<String, byte[]> entry : entries.entrySet()) {
                put(zip, entry.getKey(), entry.getValue());
                if (cloud && output.size() > CLOUD_LIMIT) throw tooLarge();
            }
        }
        if (cloud && output.size() > CLOUD_LIMIT) throw tooLarge();
        return output.toByteArray();
    }

    private Map<String, byte[]> decode(byte[] archive, boolean cloud) throws Exception {
        if (archive == null || archive.length == 0 || archive.length > (cloud ? CLOUD_LIMIT : EXPANDED_LIMIT + 1024 * 1024)) throw tooLarge();
        Map<String, byte[]> entries = new LinkedHashMap<>();
        long expanded = 0;
        try (ZipInputStream zip = new ZipInputStream(new ByteArrayInputStream(archive))) {
            ZipEntry entry;
            while ((entry = zip.getNextEntry()) != null) {
                String name = entry.getName();
                if (entry.isDirectory() || !("manifest.json".equals(name) || allowed(name)) || entries.containsKey(name) || entries.size() > ENTRY_COUNT)
                    throw new IOException("The cloud backup contains unsupported or repeated files.");
                int limit = "manifest.json".equals(name) ? 256 * 1024 : entryLimit(name);
                int available = (int)Math.min(limit, EXPANDED_LIMIT + 256 * 1024L - expanded);
                byte[] data = read(zip, available);
                expanded += data.length;
                if (expanded > EXPANDED_LIMIT + 256 * 1024) throw tooLarge();
                entries.put(name, data);
            }
        }
        byte[] rawManifest = entries.remove("manifest.json");
        if (rawManifest == null) throw new IOException("The cloud backup manifest is missing.");
        JSONObject manifest = new JSONObject(new String(rawManifest, StandardCharsets.UTF_8));
        if (!FORMAT.equals(manifest.optString("format")) || manifest.optInt("schema") != 1
                || !context.getPackageName().equals(manifest.optString("appId")) || manifest.optLong("createdAt", -1) < 0)
            throw new IOException("This backup belongs to a different app or unsupported version.");
        JSONObject files = manifest.getJSONObject("files");
        if (files.length() != entries.size()) throw new IOException("The backup file manifest is incomplete.");
        for (Map.Entry<String, byte[]> entry : entries.entrySet()) {
            JSONObject record = files.getJSONObject(entry.getKey());
            if (record.getLong("bytes") != entry.getValue().length || !hash(entry.getValue()).equals(record.getString("sha256")))
                throw new IOException("The cloud backup checksum does not match its files.");
        }
        checkBounds(entries);
        return entries;
    }

    private void rollback(Map<String, byte[]> entries, File stage, JSONArray newFiles) throws Exception {
        if (newFiles != null) {
            if (newFiles.length() > ENTRY_COUNT) throw new IOException("Invalid local restore recovery record.");
            for (int i = 0; i < newFiles.length(); i++) {
                String name = newFiles.getString(i);
                if (!allowed("files/" + name)) throw new IOException("Invalid local restore recovery path.");
                File file = target(name);
                Files.deleteIfExists(file.toPath());
                Files.deleteIfExists(new File(file.getParentFile(), file.getName() + ".playrestore").toPath());
            }
        }
        // Older versions recorded a full pre-restore snapshot instead of new file paths.
        apply(entries, stage, newFiles == null, () -> true);
    }

    private void apply(Map<String, byte[]> entries, File stage, boolean replaceFiles,
                       java.util.function.BooleanSupplier stillAllowed) throws Exception {
        requireAllowed(stillAllowed);
        Set<String> incoming = new HashSet<>();
        for (String name : entries.keySet()) if (name.startsWith("files/")) {
            requireAllowed(stillAllowed);
            String relative = name.substring(6); incoming.add(relative);
            File destination = target(relative), source = new File(stage, relative);
            File parent = destination.getParentFile();
            if (!parent.isDirectory() && !parent.mkdirs()) throw new IOException("Restored game storage is unavailable.");
            target(relative);
            File temporary = new File(parent, destination.getName() + ".playrestore");
            if (Files.isSymbolicLink(temporary.toPath())) throw new IOException("Unsafe restored game path.");
            try {
                Files.copy(source.toPath(), temporary.toPath(), StandardCopyOption.REPLACE_EXISTING);
                requireAllowed(stillAllowed); move(temporary, destination);
            }
            finally { Files.deleteIfExists(temporary.toPath()); }
        }
        for (String name : replaceFiles ? ownedFiles() : Collections.<String>emptyList()) if (!incoming.contains(name)
                && (!name.startsWith("quick-saved-games/") || entries.containsKey(LOCAL_PROGRESS))) {
            requireAllowed(stillAllowed); Files.delete(target(name).toPath());
        }
        if (entries.containsKey(WALLET)) {
            JSONObject wallet = json(entries.get(WALLET));
            SharedPreferences.Editor editor = rewards.edit();
            if (wallet.isNull("ledger_v1")) editor.remove("ledger_v1"); else editor.putString("ledger_v1", wallet.getString("ledger_v1"));
            requireAllowed(stillAllowed);
            if (!editor.commit()) throw new IOException("The restored wallet could not be saved.");
        }
        requireAllowed(stillAllowed);
        // Archives made before blueprint backup leave the local library intact.
        if (entries.containsKey(BLUEPRINTS))
            blueprints.restore(new String(entries.get(BLUEPRINTS), StandardCharsets.UTF_8));
        requireAllowed(stillAllowed);
        if (entries.containsKey(QUICK_GAME) && !quickGameProgress.setCompletedLevel(quickGameLevel(entries))) {
            throw new IOException("Quick Game progress could not be saved.");
        }
        if (entries.containsKey(LOCAL_PROGRESS)) {
            JSONObject progress = localProgress(entries), records = progress.getJSONObject("records");
            SharedPreferences.Editor recordEditor = context.getSharedPreferences("warzone_map_records", Context.MODE_PRIVATE).edit().clear();
            for (java.util.Iterator<String> keys = records.keys(); keys.hasNext();) {
                String key = keys.next(); JSONObject item = records.getJSONObject(key);
                switch (item.getString("type")) {
                    case "int": recordEditor.putInt(key, item.getInt("value")); break;
                    case "long": recordEditor.putLong(key, item.getLong("value")); break;
                    case "boolean": recordEditor.putBoolean(key, item.getBoolean("value")); break;
                    case "string": recordEditor.putString(key, item.getString("value")); break;
                }
            }
            requireAllowed(stillAllowed);
            if (!recordEditor.commit() || !context.getSharedPreferences("maze_escort_campaign", Context.MODE_PRIVATE).edit()
                    .putInt("completed", progress.getInt("mazeCompleted")).commit())
                throw new IOException("Map and Maze progress could not be saved.");
        }
        requireAllowed(stillAllowed);
        if (entries.containsKey(ACHIEVEMENTS)) achievements.restoreBackupAccount(json(entries.get(ACHIEVEMENTS)));
        requireAllowed(stillAllowed);
    }

    private File stage(Map<String, byte[]> entries) throws Exception {
        return stage(entries, () -> true);
    }

    private File stage(Map<String, byte[]> entries, java.util.function.BooleanSupplier stillAllowed) throws Exception {
        requireAllowed(stillAllowed);
        ensureBackups();
        File directory = Files.createTempDirectory(backups.toPath(), "stage-").toFile();
        try {
            for (Map.Entry<String, byte[]> entry : entries.entrySet()) if (entry.getKey().startsWith("files/")) {
                requireAllowed(stillAllowed);
                write(new File(directory, entry.getKey().substring(6)), entry.getValue());
            }
            requireAllowed(stillAllowed);
            return directory;
        } catch (Exception error) { discardStage(directory); throw error; }
    }

    private void ensureBackups() throws Exception {
        target("play-games-backups");
        if (!backups.isDirectory() && !backups.mkdirs()) throw new IOException("Local backup storage is unavailable.");
        requireDirectory(backups);
    }

    private File target(String relative) throws Exception {
        File file = new File(root, relative);
        File canonicalRoot = root.getCanonicalFile();
        if (!file.getCanonicalPath().startsWith(canonicalRoot.getPath() + File.separator)) throw new IOException("Unsafe backup path.");
        for (File part = file; part != null && !part.equals(root); part = part.getParentFile())
            if (Files.isSymbolicLink(part.toPath())) throw new IOException("Linked files are not supported in game backups.");
        return file;
    }

    private void discardStage(File directory) {
        try {
            if (!directory.getCanonicalPath().startsWith(backups.getCanonicalPath() + File.separator)
                    || !directory.getName().startsWith("stage-")) return;
            discardContents(directory);
        } catch (Exception ignored) { /* A leftover private stage must not turn a completed restore into an apparent failure. */ }
    }

    private static void discardContents(File file) throws Exception {
        if (Files.isDirectory(file.toPath(), LinkOption.NOFOLLOW_LINKS)) {
            File[] children = file.listFiles();
            if (children == null) throw new IOException("Temporary backup could not be removed.");
            for (File child : children) discardContents(child);
        }
        Files.deleteIfExists(file.toPath());
    }

    private static boolean allowed(String name) {
        if (WALLET.equals(name) || BLUEPRINTS.equals(name) || QUICK_GAME.equals(name) || LOCAL_PROGRESS.equals(name) || ACHIEVEMENTS.equals(name)) return true;
        for (String mode : MODES) if (name.matches("files/" + mode + "-saved-games/wt_[a-f0-9]{32}\\.zip")) return true;
        return name.matches("files/downloaded-maps/(?:download-[a-f0-9]{64}\\.wz|[a-f0-9]{64}\\.entry\\.json)");
    }

    private static void checkBounds(Map<String, byte[]> entries) throws Exception {
        if (!entries.containsKey(WALLET) || entries.size() > ENTRY_COUNT) throw new IOException("The backup is incomplete or contains too many files.");
        long size = 0;
        for (Map.Entry<String, byte[]> entry : entries.entrySet()) {
            int limit = entryLimit(entry.getKey());
            if (!allowed(entry.getKey()) || entry.getValue().length > limit) throw new IOException("Unsupported backup file.");
            size += entry.getValue().length;
        }
        if (size > EXPANDED_LIMIT) throw tooLarge();
        if (entries.containsKey(QUICK_GAME)) quickGameLevel(entries);
        if (entries.containsKey(LOCAL_PROGRESS)) localProgress(entries);
    }

    private static int entryLimit(String name) {
        if (LOCAL_PROGRESS.equals(name)) return 2 * 1024 * 1024;
        if (ACHIEVEMENTS.equals(name)) return 8 * 1024 * 1024;
        if (QUICK_GAME.equals(name)) return Integer.toString(QuickTowersProgress.LAST_LEVEL).length();
        return BLUEPRINTS.equals(name) ? BLUEPRINT_BYTES : ENTRY_LIMIT;
    }

    private static int quickGameLevel(Map<String, byte[]> entries) throws IOException {
        String value = new String(entries.get(QUICK_GAME), StandardCharsets.UTF_8);
        if (!value.matches("[0-9]+")) throw new IOException("Invalid Quick Game progress in the backup.");
        int level = Integer.parseInt(value);
        if (level > QuickTowersProgress.LAST_LEVEL) throw new IOException("Invalid Quick Game progress in the backup.");
        return level;
    }

    private static JSONObject localProgress(Map<String, byte[]> entries) throws Exception {
        JSONObject progress = new JSONObject(new String(entries.get(LOCAL_PROGRESS), StandardCharsets.UTF_8));
        int completed = progress.getInt("mazeCompleted");
        if (completed < 0 || completed > 15) throw new IOException("Invalid Maze progress.");
        JSONObject records = progress.getJSONObject("records");
        if (records.length() > 20000) throw new IOException("Too many map records.");
        for (java.util.Iterator<String> keys = records.keys(); keys.hasNext();) {
            String key = keys.next();
            if (key.length() > 300 || !key.matches("[A-Za-z0-9_.:-]+")) throw new IOException("Invalid map record key.");
            JSONObject item = records.getJSONObject(key); Object value = item.get("value");
            switch (item.getString("type")) {
                case "int":
                    if (!(value instanceof Number) || item.getLong("value") < 0 || item.getLong("value") > Integer.MAX_VALUE
                            || item.getDouble("value") != item.getLong("value")) throw new IOException("Invalid map count.");
                    break;
                case "long":
                    if (!(value instanceof Number) || item.getLong("value") < 0
                            || item.getDouble("value") != item.getLong("value")) throw new IOException("Invalid map time.");
                    break;
                case "boolean": if (!(value instanceof Boolean)) throw new IOException("Invalid map completion."); break;
                case "string": if (!(value instanceof String) || ((String)value).length() > 160) throw new IOException("Invalid map progress text."); break;
                default: throw new IOException("Invalid map progress type.");
            }
        }
        return progress;
    }

    private static void requireRegular(File file) throws Exception {
        if (!Files.isRegularFile(file.toPath(), LinkOption.NOFOLLOW_LINKS)) throw new IOException("A backup file is missing or linked.");
    }
    private static void requireDirectory(File file) throws Exception {
        if (!Files.isDirectory(file.toPath(), LinkOption.NOFOLLOW_LINKS)) throw new IOException("A backup folder is missing or linked.");
    }
    private static byte[] read(File file, int limit) throws Exception {
        requireRegular(file);
        if (file.length() > limit) throw tooLarge();
        try (InputStream input = Files.newInputStream(file.toPath())) { return read(input, limit); }
    }
    private static byte[] read(InputStream input, int limit) throws Exception {
        ByteArrayOutputStream output = new ByteArrayOutputStream(); byte[] buffer = new byte[8192]; int count;
        while ((count = input.read(buffer)) != -1) {
            if (count > limit - output.size()) throw tooLarge();
            output.write(buffer, 0, count);
        }
        return output.toByteArray();
    }
    private static void write(File file, byte[] data) throws Exception {
        File parent = file.getParentFile();
        if (!parent.isDirectory() && !parent.mkdirs()) throw new IOException("Backup storage is unavailable.");
        if (Files.isSymbolicLink(file.toPath()) || Files.isSymbolicLink(parent.toPath())) throw new IOException("Unsafe backup storage path.");
        try (FileOutputStream output = new FileOutputStream(file)) { output.write(data); output.getFD().sync(); }
    }
    private static void move(File source, File destination) throws Exception {
        try { Files.move(source.toPath(), destination.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE); }
        catch (AtomicMoveNotSupportedException ignored) { Files.move(source.toPath(), destination.toPath(), StandardCopyOption.REPLACE_EXISTING); }
    }
    private static void put(ZipOutputStream zip, String name, byte[] data) throws Exception {
        zip.putNextEntry(new ZipEntry(name)); zip.write(data); zip.closeEntry();
    }
    private static String hash(byte[] data) throws Exception {
        StringBuilder result = new StringBuilder();
        for (byte value : MessageDigest.getInstance("SHA-256").digest(data)) result.append(String.format(Locale.ROOT, "%02x", value & 255));
        return result.toString();
    }
    private static IOException tooLarge() {
        return new IOException("The local backup is too large for Google Play Games (3 MB maximum). All local saves and Crystals have been kept.");
    }

    private static void requireAllowed(java.util.function.BooleanSupplier stillAllowed) throws IOException {
        if (stillAllowed == null || !stillAllowed.getAsBoolean()) throw new IOException("Cloud restore was cancelled.");
    }
}
