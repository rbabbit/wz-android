
    
    let WZ_LAUNCH_OPTIONS_MAPPING = {
      'load_music': 'launchOption_loadMusic',
      'load_classic_terrain': 'launchOption_loadClassicTerrain',
      'debug_warning': 'launchOption_DebugWarning',
      'debug_info': 'launchOption_DebugInfo',
      'debug_3d': 'launchOption_Debug3D'
    }
    
    var Module; // populated once setting up to start game - must be a global for the additional data package scripts to find it (music, etc)
    var LaunchedModule; // set once createWZModule succeeds
    var errorLog = [];
    var shouldSaveErrors = true; // whether to store error output in errorLog for later easy viewing
    var statusElement = document.getElementById('status');
    var progressElement = document.getElementById('progress');
    const originalStartButtonContents = document.getElementById('start-button').innerHTML;
    
    // Platform detection
    function wz_detect_platform() {
      let platformValue = (function() {
        // Modern method, accurate, but only works on Chromium browsers (currently)
        if (typeof navigator.userAgentData !== 'undefined' && navigator.userAgentData != null) {
          return navigator.userAgentData.platform;
        }
        // Deprecated, but still available in many cases
        if (typeof navigator.platform !== 'undefined') {
            if (typeof navigator.userAgent !== 'undefined' && /android/.test(navigator.userAgent.toLowerCase())) {
              // Android device navigator.platform is often set as 'linux', so use userAgent detection
              return 'android';
            }
            if (navigator.platform.match(/Mac/)) {
              // Sometimes an iPad may masquerade as a Mac
              if (navigator.maxTouchPoints && navigator.maxTouchPoints > 2) {
                return 'ipad'; // Probably an iPad
              }
            }
            return navigator.platform;
        }
        return 'unknown';
      })().toLowerCase();
      
      let macosPlatforms = /(macintosh|macintel|macos)/i;
      let iosPlatforms = /(iphone|ipad)/i;
      let windowsPlatforms = /(win32|win64|windows)/i;
      
      var result = 'unknown';
      if (macosPlatforms.test(platformValue)) {
        result = "macos";
      } else if (iosPlatforms.test(platformValue)) {
        result = "ios";
      } else if (windowsPlatforms.test(platformValue)) {
        result = "windows";
      } else if (/android/.test(platformValue)) {
        result = "android";
      } else if (/linux/.test(platformValue)) {
        result = "linux";
      }
      return result;
    }
    let WZ_BROWSER_PLATFORM = wz_detect_platform();
    
    function wz_detect_mobile() {
      // Modern method, accurate, but only works on Chromium browsers (currently)
      if (typeof navigator.userAgentData !== 'undefined' && navigator.userAgentData != null) {
        return navigator.userAgentData.mobile;
      }
      // Deprecated method
      if (typeof navigator.userAgent !== 'undefined' && navigator.userAgent.indexOf('Mobile') !== -1) {
        return true;
      }
      return false;
    }
    function wz_default_pwa_installable() {
      // Always default-installable on Android and iOS
      if (/(android|ios)/.test(WZ_BROWSER_PLATFORM)) {
        return true;
      }
      // On Windows, Linux, macOS: only default-installable if "mobile" device
      if (/(windows|linux|macos)/.test(WZ_BROWSER_PLATFORM)) {
        return wz_detect_mobile();
      }
      // Otherwise, default to installable?
      return true;
    }

    let WZ_MINIMUM_MAX_MEMORY_MIB = 512;
    let WZ_DEFAULT_MAX_MEMORY_MIB = (() => {
      if (/(ios|android)/.test(WZ_BROWSER_PLATFORM)) {
        // Default to something less on mobile devices (especially iPhone / iPad, due to current WebKit limitations)
        return 1024; // 1 GB
      }
      return 1536; // Default to 1.5 GB
    })();
    const WZ_MAZE_ESCORT = new URLSearchParams(location.search).get('escort') === '1';
    let WZ_DATA_FILES_URL_SUBDIR = (() => {
      return window.location.pathname.replace(/[^/]*$/, '');
    })();
    let WZ_DATA_FILES_URL_HOST = (() => {
      if (window.location.hostname == 'play.wz2100.net') {
        return 'https://data.'+window.location.hostname;
      } else {
        return '';
      }
    })();
    let WZ_VIDEO_SEQUENCES_BASE_URL = (() => {
      if (window.location.hostname == 'play.wz2100.net') {
        return 'https://data.play.wz2100.net/sequences/';
      } else {
        return 'sequences/'; // default is just relative to current path
      }
    })();
    let WZ_MUSIC_PKG_SUBDIR = 'pkg/music/';
    let WZ_TERRAIN_PKG_SUBDIR = 'pkg/terrain_overrides/';
    var WZ_CONFIG_DIR_SUFFIX = null; // initialized after async script load
    
    // Localstorage persistence of launch (and other) options
    function storageAvailable(type) {
      let storage;
      try {
        storage = window[type];
        const x = "__storage_test__";
        storage.setItem(x, x);
        storage.removeItem(x);
        return true;
      } catch (e) {
        return (
          e instanceof DOMException &&
          // everything except Firefox
          (e.code === 22 ||
            // Firefox
            e.code === 1014 ||
            // test name field too, because code might not be present
            // everything except Firefox
            e.name === "QuotaExceededError" ||
            // Firefox
            e.name === "NS_ERROR_DOM_QUOTA_REACHED") &&
          // acknowledge QuotaExceededError only if there's something already stored
          storage &&
          storage.length !== 0
        );
      }
    }
    let LOCALSTORAGE_AVAILABLE = storageAvailable("localStorage");
    
    function wz_save_launch_options() {
      if (!LOCALSTORAGE_AVAILABLE) {
        console.log('localStorage is not available - launch options not persisted');
        return;
      }
      Object.entries(WZ_LAUNCH_OPTIONS_MAPPING).forEach(([k,v]) => {
        localStorage.setItem(k, document.getElementById(v)?.checked);
      })
      // Also save the chosen override for the maximum memory limit
      localStorage.setItem('memoryLimitMiB', document.getElementById('launchOption_wasmMemoryLimit').value);
      // And other select values
      localStorage.setItem('desktopPWA', document.getElementById('launchOption_desktopPWA').value);
    }
    
    function loadLocalStorageValueIntoSelect(selectId, key, valueTransformer, valueToOptionTextTransformer) {
      let el = document.getElementById(selectId);
      if (!el) {
        throw Error(`Can't find element: ${selectId}`);
      }
      let value = localStorage.getItem(key);
      if (valueTransformer) {
        value = valueTransformer(value);
      }
      if (value === null) {
        return;
      }
      for (var i = 0; i < el.options.length; i++) {
        if (el.options[i].value == value) {
          el.options[i].selected = true;
          return;
        }
      }
      // didn't find it - add new option
      let text = (valueToOptionTextTransformer) ? valueToOptionTextTransformer(value) : value;
      let opt = document.createElement('option');
      opt.value = value;
      opt.innerHTML = text;
      el.appendChild(opt);
      opt.selected = true;
    }
    
    function wz_restore_launch_options() {
      if (!LOCALSTORAGE_AVAILABLE) {
        console.log('localStorage is not available - launch options not restored');
        return;
      }
      Object.entries(WZ_LAUNCH_OPTIONS_MAPPING).forEach(([k,v]) => {
        let el = document.getElementById(v);
        if (!el) {
          return;
        }
        let checkedValue = localStorage.getItem(k);
        if (checkedValue !== null) {
          if (checkedValue && checkedValue !== "false") {
            el.checked = true;
          } else {
            el.checked = false;
          }
        }
      })
      // Also load the current value for the maximum memory limit
      loadLocalStorageValueIntoSelect('launchOption_wasmMemoryLimit', 'memoryLimitMiB', 
        (val) => {
          if (!val) {
            val = WZ_DEFAULT_MAX_MEMORY_MIB;
          }
          return adjustMaxMemoryMiBIfLastRunFailed(val);
        },
        (val) => {
          if (val >= 1024) {
            let GBval = (val / 1024).toFixed(2);
            return `(Auto) ${GBval} GB`;
          } else {
            return `(Auto) ${val} MB`;
          }
        }
      );
      // And the desktop PWA install override
      loadLocalStorageValueIntoSelect('launchOption_desktopPWA', 'desktopPWA', 
        (val) => {
          if (val !== null && val === 'available') {
            return 'available';
          }
          return 'hidden';
        }
      );
    }

    function wz_handle_desktop_pwa_installable() {
      let default_pwa_installable = wz_default_pwa_installable();
      if (default_pwa_installable || isRunningStandalone()) {
        document.getElementById('launchOptionContainer_desktopPWA').hidden = true;
      } else {
        document.getElementById('launchOptionContainer_desktopPWA').hidden = false;
        if (LOCALSTORAGE_AVAILABLE) {
          // always check the override setting
          let checkedValue = localStorage.getItem('desktopPWA');
          if (checkedValue !== null && checkedValue === 'available') {
            // do not disable the PWA install
            return;
          }
        }
        // disable the PWA install - must happen early in the page load!
        document.querySelector('link[rel="manifest"]').remove();
      }
    }

    function wz_js_get_config_dir_path()
    {
      if (WZ_CONFIG_DIR_SUFFIX === null) {
        console.error('Config dir not initialized yet');
      }
      return '/warzone2100' + (WZ_MAZE_ESCORT ? '-maze-escort' : WZ_CONFIG_DIR_SUFFIX);
    }
    
    // Deletes the current configuration directory
    function wz_reset_config_dir() {
      let databaseName = wz_js_get_config_dir_path();
      // Emscripten's IDBFS FS uses the path as the database name
      try {
        var req = indexedDB.deleteDatabase(databaseName);
        req.onsuccess = function () {
          console.log("Database deleted");
        };
        req.onerror = function () {
          console.log("Couldn't delete database - error");
          alert('Failed to clear / reset Warzone 2100 configuration directory');
        };
        req.onblocked = function () {
          console.log("Couldn't delete database - operation blocked");
          alert('Failed to clear / reset Warzone 2100 configuration directory - operation blocked');
        };
      }
      catch (e) {
        console.error(e);
      }
    }
    
    // DOM manipulation functions
    
    function wz_open_options_modal() {
      const launchoptions_modal = document.querySelector('#launchOptions');
      const modal = bootstrap.Modal.getOrCreateInstance(launchoptions_modal);
      modal.show();
      
      // Trigger check for persistent storage, so current status can be displayed
      if (navigator.storage && navigator.storage.persist && navigator.storage.persisted) {
        document.body.classList.remove('persist-enabled', 'persist-disabled');
        navigator.storage.persisted().then((persistent) => {
          if (persistent) {
            console.debug("Storage will not be cleared except by explicit user action");
            document.body.classList.remove('persist-disabled');
            document.body.classList.add('persist-enabled');
          } else {
            console.debug("Storage may be cleared by the UA under storage pressure.");
            document.body.classList.remove('persist-enabled');
            document.body.classList.add('persist-disabled');
          }
        });
      }
      else {
        console.debug("Storage persistence API unavailable");
        document.body.classList.remove('persist-enabled');
        document.body.classList.add('persist-disabled');
      }
    }
    function wz_dismiss_options_modal() {
      wz_save_launch_options();
      const launchoptions_modal = document.querySelector('#launchOptions');
      const modal = bootstrap.Modal.getInstance(launchoptions_modal);
      modal.hide();
    }
    function wz_open_logs_modal() {
      const displaylogs_modal = document.querySelector('#displayErrorLogs');
      let logsTextarea = document.getElementById('errorLogsTextArea');
      logsTextarea.value = errorLog.join('\n');
      const modal = bootstrap.Modal.getOrCreateInstance(displaylogs_modal);
      modal.show();
    }
    function wz_dismiss_logs_modal() {
      const displaylogs_modal = document.querySelector('#displayErrorLogs');
      const modal = bootstrap.Modal.getInstance(displaylogs_modal);
      modal.hide();
    }
    function wz_dismiss_reset_data_prompt_modal() {
      const resetdataprompt_modal = document.querySelector('#resetDataPrompt');
      const modal = bootstrap.Modal.getInstance(resetdataprompt_modal);
      modal.hide();
    }
    function wz_display_loading_error(errorStr) {
      document.getElementById('loading-error').style.display = 'block';
      document.getElementById('loading-error-message').innerText = errorStr;
      document.getElementById('loading-game').style.display = 'none';
      document.getElementById('nav-options-button').disabled = false;
      wz_js_display_loading_indicator(0);
    }
    function wz_display_runtime_error(errorStr) {
      document.getElementById('runtimeErrToastContainer').style.display = 'block';
      let errorDetailsEl = document.getElementById('runtimeErrorDetails');
      if (errorDetailsEl.innerHTML.trim().length == 0) { // only set this once
        document.getElementById('runtimeErrorDetails').innerText = errorStr;
      }
      bootstrap.Toast.getOrCreateInstance(document.getElementById('runtimeErrToast')).show();
    }
    function wz_display_update_available_refresh_needed() {
      if (LaunchedModule && LaunchedModule.hasOwnProperty('pauseMainLoop')) {
        LaunchedModule.pauseMainLoop(); // a bit of a hack...
      }
      console.log('An update is available - please refresh');
      const myModal = bootstrap.Modal.getOrCreateInstance(document.getElementById('refreshForUpdate'), {keyboard: false, backdrop: 'static'});
      myModal.show();
    }
    function wz_display_unsupported_browser_msg(missingFeatures) {
      document.getElementById('unsupported-browser').style.display = 'block';
      document.getElementById('missing-features').innerText = missingFeatures.join(', ');
      document.getElementById('initial-load-spinner').style.display = 'none';
      document.getElementById('launch-game').style.display = 'none';
    }
    function wz_display_launch_game_msg() {
      document.getElementById('launch-game').style.display = 'block';
      document.getElementById('initial-load-spinner').style.display = 'none';
    }
    function wz_block_start_now_button_for_pending_update() {
      var startButton = document.getElementById('start-button');
      startButton.disabled = true;
      startButton.innerHTML = `<span id="start-button-spinner" class="spinner-border spinner-border-sm me-2" aria-hidden="true"></span>Loading`;
    }
    function wz_unblock_start_now_button() {
      var startButton = document.getElementById('start-button');
      startButton.disabled = false;
      startButton.innerHTML = originalStartButtonContents;
    }
    
    // Loading data / starting the game
    
    async function loadScriptAsync(url) {
      return new Promise((resolve, reject) => {
        const element = document.createElement('script');
        element.src = url;
        element.type = 'text/javascript';
        element.async = true;
        element.onload = () => resolve();
        element.onerror = () => reject();
        document.head.appendChild(element);
      });
    }
    
    function adjustMaxMemoryMiBIfLastRunFailed(currentMaxMemoryMiB) {
      if (!LOCALSTORAGE_AVAILABLE) {
        return currentMaxMemoryMiB; 
      }
      // Check any last stored unsuccessful run attempt
      let lastRunJSON = localStorage.getItem("lastRun_Details");
      if (lastRunJSON) {
        let lastRun = JSON.parse(lastRunJSON);
        if (!lastRun['success'] && lastRun['maxMem'] && lastRun['maxMem'] >= 1073741824) {
          // Start this run at the memory we got for the last attempt, minus a buffer to account for data files, etc
          let adjustedMaxMemoryBytes = lastRun['maxMem'] - 268435456; // - 256 MiB
          let adjustedMaxMemoryMiB = Math.floor(adjustedMaxMemoryBytes / 1024 / 1024);
          return Math.min(adjustedMaxMemoryMiB, currentMaxMemoryMiB);
        }
      }
      return currentMaxMemoryMiB;
    }
    
    function allocateWZWasmMemory() {
      let initialMemory = 268435456; // 256 MB
      let maximumMemoryMiB = parseInt(document.getElementById('launchOption_wasmMemoryLimit').value, 10) || WZ_DEFAULT_MAX_MEMORY_MIB;
      if (maximumMemoryMiB < WZ_MINIMUM_MAX_MEMORY_MIB) {
        console.error(`Memory limit set too low: ${maximumMemoryMiB} - resetting to ${WZ_MINIMUM_MAX_MEMORY_MIB}`);
        maximumMemoryMiB = WZ_MINIMUM_MAX_MEMORY_MIB;
      }
      let maximumMemory = maximumMemoryMiB * 1024 * 1024;
      
      let wasmMemory;
      let retryAllocate = false;
      do {
        retryAllocate = false;
        try {
          wasmMemory = new WebAssembly.Memory({
              "initial": initialMemory / 65536,
              "maximum": maximumMemory / 65536,
              "shared": true
          });
        } catch (e) {
          if (e instanceof RangeError) {
            // reduce maximumMemory and try again - some browsers / systems may fail out because starting maximum is too high
            if (maximumMemory > 1073741824) { // > 1GiB
              maximumMemory -= 268435456; // reduce by 256 MiB chunks
            } else if (maximumMemory >= 805306368) { // >= 768 MiB
              maximumMemory -= 134217728; // reduce by 128 MiB chunks
            } else {
              console.error("Failed to allocate memory of necessary size - please restart your browser");
              throw Error("Failed to allocate memory of necessary size - please restart your browser");
            }
            retryAllocate = true;
          }
          else {
            throw e;
          }
        }
      } while (retryAllocate);
      
      if (!(wasmMemory.buffer instanceof SharedArrayBuffer)) {
          console.error("Requested a shared WebAssembly.Memory but the returned buffer is not a SharedArrayBuffer, indicating that while the browser has SharedArrayBuffer it does not have WebAssembly threads support - you may need to set a flag");
          throw Error("bad memory");
      }
      
      let initialMB = initialMemory / 1024 / 1024;
      let maximumMB = maximumMemory / 1024 / 1024;
      console.log(`WebAssembly.Memory {allocated: ${initialMB} MiB, maximum memory: ${maximumMB} MiB}`);
      
      return { wasmMemory: wasmMemory, maximumMemory: maximumMemory };
    }

    function constructWZModuleConfig(additional_command_line_args) {
      // Initial Module configuration
      let Module = {
        preRun: [],
        postRun: [],
        print: (function() {
          return function(text) {
          if (arguments.length > 1) text = Array.prototype.slice.call(arguments).join(' ');
          window.dispatchEvent(new CustomEvent('blocknight-engine-output', {
            detail: { channel: 'stdout', text: String(text) }
          }));
          console.log(text);
          };
        })(),
        printErr: (function() {
          errorLog = [];
          return (...args) => {
            const text = args.join(' ');
            window.dispatchEvent(new CustomEvent('blocknight-engine-output', {
              detail: { channel: 'stderr', text: text }
            }));
            if (shouldSaveErrors) {
              errorLog.push(text);
            }
          };
        })(),
        canvas: (function() {
          var canvas = document.getElementById('canvas');
          // As a default initial behavior, pop up an alert when webgl context is lost. To make your
          // application robust, you may want to override this behavior before shipping!
          // See http://www.khronos.org/registry/webgl/specs/latest/1.0/#5.15.2
          canvas.addEventListener("webglcontextlost", function(e) { alert('WebGL context lost. You will need to reload the page.'); e.preventDefault(); }, false);
          return canvas;
        })(),
        setStatus: function(text) {
          if (!this.setStatus.last) this.setStatus.last = { time: Date.now(), text: '' };
          if (text === this.setStatus.last.text) return;
          var m = text.match(/([^(]+)\((\d+(\.\d+)?)\/(\d+)\)/);
          var now = Date.now();
          if (m && now - this.setStatus.last.time < 30) return; // if this is a progress update, skip it if too soon
          this.setStatus.last.time = now;
          this.setStatus.last.text = text;
          if (m) {
            progressElement.value = parseInt(m[2])*100;
            progressElement.max = parseInt(m[4])*100;
            progressElement.hidden = false;
          } else {
            progressElement.value = null;
            progressElement.max = null;
            progressElement.hidden = true;
          }
          statusElement.innerHTML = text;
        },
        totalDependencies: 0,
        monitorRunDependencies: function(left) {
          this.totalDependencies = Math.max(this.totalDependencies, left);
          this.setStatus(left ? 'Preparing... (' + (this.totalDependencies-left) + '/' + this.totalDependencies + ')' : 'All downloads complete.');
        }
      };
    
      function wz_pre_run_fixup_canvas(Module) {
        Module.canvas.style.backgroundColor = "black";
      }

      function blockNightPrepareCustomMapDirectory(Module) {
        Module.FS_createPath('/', 'data', true, true);
        Module.FS_createPath('/data', 'mp', true, true);
        Module.FS_createPath('/data/mp', 'multiplay', true, true);
        Module.FS_createPath('/data/mp/multiplay', 'maps', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', '2c-blocknight20', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', '2c-TowerDefense2_m', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'td1_v3', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'greenhaven-beginner', true, true);
        // BEGIN TOWERS 0.19 LEVEL DIRECTORIES
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e01', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e02', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e03', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e04', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e05', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e06', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e07', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e08', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e09', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e10', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e11', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e12', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e13', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e14', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-e15', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m01', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m02', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m03', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m04', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m05', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m06', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m07', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m08', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m09', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m10', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m11', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m12', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m13', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m14', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-m15', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h01', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h02', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h03', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h04', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h05', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h06', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h07', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h08', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h09', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h10', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h11', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h12', true, true);
        Module.FS_createPath('/data/mp/multiplay/maps', 'wt-h13', true, true);
        Module.FS_createPath('/data/mp', 'tests', true, true);
        Module.FS_createPath('/data/mp/tests', 'levels', true, true);
        // END TOWERS 0.19 LEVEL DIRECTORIES
        Module.FS_createPath('/data/mp', 'SurvivalMod', true, true);
        Module.FS_createPath('/data/mp', 'diffs', true, true);
        Module.FS_createPath('/data/mp/diffs', 'x1_5_WZmodBig', true, true);
        Module.FS_createPath('/data/mp/diffs/x1_5_WZmodBig', 'stats', true, true);
        Module.FS_createPath('/data/mp/diffs', 'x2_2_WZmodBig', true, true);
        Module.FS_createPath('/data/mp/diffs/x2_2_WZmodBig', 'stats', true, true);

        // The phone gesture bridge uses Warzone's own middle-mouse camera pan.
        // Install the binding after IDBFS has loaded but before main() reads
        // the config. This removes the latency of translating drags to keys.
        const originalRemoveRunDependency = Module.removeRunDependency.bind(Module);
        Module.removeRunDependency = function(id) {
          if (id === 'persistent_warzone2100_config_dir'
              && !Module.blockNightTouchConfigInstalled) {
            Module.blockNightTouchConfigInstalled = true;
            const configDir = Module.WZVAL_configDirPath || wz_js_get_config_dir_path();
            const configPath = configDir + '/config';
            const quickRadarZoom = window.QuickTowers?.radarZoom;
            const touchConfig = '[General]\n'
              + 'configVersion=4\n'
              + 'autosaveEnabled=false\n'
              + 'cameraSpeed=1400\n'
              + 'mouseKeyPan=2\n'
              + 'mouseKeyRotate=0\n'
              + 'RightClickOrders=0\n'
              + 'radarJump=1\n'
              + 'groupmenu=0\n'
              + 'optionsButtonVisibility=0\n'
              + 'cameraAccel=0\n'
              + (quickRadarZoom ? `rotateRadar=false\nradarZoom=${quickRadarZoom}\n` : '');
            let graphicsConfig = 'terrainMode=1\nterrainShadingQuality=512\ntextureSize=2048\n';
            // SwiftShader advertises compressed arrays but renders this terrain black.
            // Apply the narrow fallback here because startup recreates native config.
            let graphicsProbe;
            try {
              graphicsProbe = document.createElement('canvas').getContext('webgl2');
              const info = graphicsProbe?.getExtension('WEBGL_debug_renderer_info');
              const renderer = info ? String(graphicsProbe.getParameter(info.UNMASKED_RENDERER_WEBGL)) : '';
              const softwareFallback = /swiftshader/i.test(renderer);
              if (softwareFallback) graphicsConfig += 'textureCompression=0\n';
              Module.blockNightGraphicsCompatibility = {renderer, uncompressedTerrain:softwareFallback};
            } catch (_) { /* Retain the native compression choice if detection is unavailable. */ }
            finally { graphicsProbe?.getExtension('WEBGL_lose_context')?.loseContext(); }
            let previousConfig = '';
            try { previousConfig = Module.FS.readFile(configPath, { encoding: 'utf8' }); } catch (_) {}
            const audioLevels = ['cdvol', 'fxvol', 'voicevol'].map(key => {
              const value = previousConfig.match(new RegExp('^' + key + '=(\\d+)', 'm'))?.[1];
              return value === undefined ? '' : key + '=' + Math.max(0, Math.min(100, Number(value))) + '\n';
            }).join('');
            const musicConfig = 'music_enabled=' + (window.WarzoneMusic?.enabled ? '1' : '0') + '\n' + audioLevels;
            try { Module.FS_unlink(configPath); } catch (_) {}
            Module.FS_createDataFile(configDir, 'config',
              new TextEncoder().encode(touchConfig + graphicsConfig + musicConfig), true, true, true);
            window.WarzoneNativeNotifications.prepare(Module, configDir);
            // Apply startup choices after IDBFS restores saved preferences and
            // before the official playlist loads. No battle-menu navigation.
            if (window.WarzoneMusic?.applySelection(Module, configDir) === false) return;
          }
          return originalRemoveRunDependency(id);
        };
      }
    
      function wz_handle_post_run(Module) {
        Module.wzEncounteredPostRun = true;
      }
  
      Module['preRun'].push(blockNightPrepareCustomMapDirectory);
      // Only the Towers entry point owns these two routine success notices.
      // MEMFS is shared with the native worker and is not persisted with saves.
      Module['preRun'].push(module => module.FS.writeFile('/tmp/warzone-towers-ui-v34', '1'));
      function blockNightPrepareDemolitionIntent(module) {
        const path = '/data/mp/multiplay/script/rules/warzone-towers-demolition-intent.json';
        // includeJSON's quiet flag still logs a missing native file. Seed only
        // a new runtime; native GameLoaded remains responsible for revocation.
        if (module.FS.analyzePath(path).exists) return;
        module.FS.mkdirTree('/data/mp/multiplay/script/rules');
        module.FS.writeFile(path, JSON.stringify({intent:'', active:false}), {encoding:'utf8'});
      }
      Module['preRun'].push(blockNightPrepareDemolitionIntent);
      Module['preRun'].push(module => window.WarzoneMusic.prepare(module));
      Module['preRun'].push(wz_pre_run_fixup_canvas);
      Module['postRun'].push(wz_handle_post_run);
      Module.arguments = ['--configdir='+wz_js_get_config_dir_path()];
      if (WZ_VIDEO_SEQUENCES_BASE_URL !== null) {
        Module.arguments.push('--videourl='+WZ_VIDEO_SEQUENCES_BASE_URL);
      }
      if (additional_command_line_args) {
        Module.arguments = Module.arguments.concat(additional_command_line_args);
      }
      const towerMap = new URLSearchParams(location.search).get('map');
      Module.arguments.push(towerMap === 'td1' ? '--skirmish=warzonetowers-td1.json' : '--skirmish=warzonetowers.json');
      if (towerMap === 'beginner' && !window.__warzoneDuelConfig) Module.arguments[Module.arguments.length - 1] = '--skirmish=warzonetowers-beginner.json';
      // BEGIN TOWERS 0.19 LEVEL ARGUMENT
      const newTowerLevels = ["simplee01","simplee02","simplee03","simplee04","simplee05","simplee06","simplee07","simplee08","simplee09","simplee10","simplee11","simplee12","simplee13","simplee14","simplee15","simplee16","simplee17","simplem01","simplem02","simplem03","simplem04","simplem05","simplem06","simplem07","simplem08","simplem09","simplem10","simplem11","simplem12","simplem13","simplem14","simplem15","simplem16","simplem17","simpleh01","simpleh02","simpleh03","simpleh04","simpleh05","simpleh06","simpleh07","simpleh08","simpleh09","simpleh10","simpleh11","simpleh12","simpleh13","simpleh14","simpleh15","simpleh16","easy01","easy02","easy03","easy04","easy05","easy06","easy07","easy08","easy09","easy10","easy11","easy12","easy13","easy14","easy15","medium01","medium02","medium03","medium04","medium05","medium06","medium07","medium08","medium09","medium10","medium11","medium12","medium13","medium14","medium15","hard01","hard02","hard03","hard04","hard05","hard06","hard07","hard08","hard09","hard10","hard11","hard12","hard13"];
      if (!window.__warzoneDuelConfig && newTowerLevels.includes(towerMap)) Module.arguments[Module.arguments.length - 1] = '--skirmish=towers-' + towerMap + '.json';
      // END TOWERS 0.19 LEVEL ARGUMENT
    
      Module['locateFile'] = function(path, prefix) {
        if (WZ_MAZE_ESCORT && path === 'warzone2100.data') {
          return WZ_DATA_FILES_URL_SUBDIR + 'escort/' + path;
        }
        // This Towers-only native notice build has its own matched runtime.
        if (path === 'warzone2100.wasm') return prefix + 'warzone2100-towers-052.wasm';
        // Custom handling for .data files
        if (path.endsWith(".data")) {
          // NOTE: Prefix is not guaranteed to be set for these by the preloader, so construct the paths manually
        
          // Shared data files
          // - music
          if (path === 'warzone2100-music.data') {
            let musicDataURL = WZ_DATA_FILES_URL_HOST + WZ_DATA_FILES_URL_SUBDIR + WZ_MUSIC_PKG_SUBDIR + path;
            console.debug('Loading: ' + musicDataURL);
            return musicDataURL;
          }
          // - terrain_overrides
          if (path.startsWith('warzone2100-terrain-')) {
            let terrainDataURL = WZ_DATA_FILES_URL_HOST + WZ_DATA_FILES_URL_SUBDIR + WZ_TERRAIN_PKG_SUBDIR + path;
            console.debug('Loading: ' + terrainDataURL);
            return terrainDataURL;
          }
        
          // Regular build-specific data files
          var dataURL = WZ_DATA_FILES_URL_HOST + WZ_DATA_FILES_URL_SUBDIR + path;
          console.debug('Loading: ' + dataURL);
          return dataURL;
        }
        // otherwise, use the default, the prefix (JS file's dir) + the path
        return prefix + path;
      }
      
      return Module;
    }

    function startGame() {
      // Make canvas visible
      document.getElementById('loading-game').style.display = 'block';
      document.getElementById('launch-game').style.display = 'none';
      document.getElementById('footer').style.display = 'none';
      document.getElementById('nav-options-button').disabled = true;
      window.scroll({
        top: 0,
        left: 0,
        behavior: "instant",
      });
      var startButton = document.getElementById('start-button');
      startButton.disabled = false;
      startButton.hidden = true;
      wz_js_display_loading_indicator(1);
      window.wz_starting_game = true;
      
      function actuallyStartGame(Module) {
        setTimeout( function() {
          
          // try to create WebAssembly.Memory
          let {wasmMemory, maximumMemory} = allocateWZWasmMemory();
          Module["wasmMemory"] = wasmMemory;
          Module["wzMaximumMemory"] = maximumMemory;
          
          if (LOCALSTORAGE_AVAILABLE) {
            // Store this attempt, for future use
            localStorage.setItem('lastRun_Details', JSON.stringify({ maxMem: maximumMemory, success: 0, time: (new Date()).getTime() }));
          }
          
          createWZModule(Module).then(function(ResultModule) {
            // this is reached when everything is ready, and you can call methods on ResultModule
            
            // Store the launched module in a global
            LaunchedModule = ResultModule;
            
            // Hide the loading-game panel
            document.getElementById('loading-game').style.display = 'none';
            // Since some browsers (i.e. Safari) won't show the spinner animation when WZ's main thread is blocked
            // Also display "Loading ..." text
            document.getElementById('spin-loading-text').style.display = 'inline-block';
            
            // On first-run, register service worker *after* everything has loaded
            wz_serviceworker_register();
            
            // Handle triggering update modal
            if (window.wz_update_pending) {
              wz_display_update_available_refresh_needed();
            }
            
            if (LOCALSTORAGE_AVAILABLE) {
              // Store this successful run, for future use
              localStorage.setItem('lastRun_Details', JSON.stringify({ maxMem: maximumMemory, success: 1, time: (new Date()).getTime() }));
            }
          })
          .catch((error) => {
            // Failed to create / load
            const blockNightError = error?.stack || error?.message || String(error);
            console.error(blockNightError);
            try { window.BlockNightAndroid.engineFailed(blockNightError); } catch (_) {}
            wz_display_loading_error(error.message);
          });
        }, 10);
      }
      
      // customize initial Module config
      Module = constructWZModuleConfig();
      
      let WZ_LAUNCH_OPTIONS = {};
      Object.entries(WZ_LAUNCH_OPTIONS_MAPPING).forEach(([k,v]) => {
        WZ_LAUNCH_OPTIONS[k] = document.getElementById(v)?.checked;
      })
      wz_save_launch_options();
      let data_load_promises = [];
      
      // additional debug flags
      Object.entries(WZ_LAUNCH_OPTIONS).forEach(([k,v]) => {
        if (k.startsWith('debug_') && v) {
          Module.arguments.push('--debug='+k.substring(k.indexOf('_') + 1));
        }
      })
      
      // optional data file loads
      let start_optional_promises = data_load_promises.length;
      if (!window.BlockNightAndroid && WZ_LAUNCH_OPTIONS['load_music']) {
        data_load_promises.push(loadScriptAsync(WZ_MUSIC_PKG_SUBDIR + 'warzone2100-music.js'));
      }
      if (WZ_LAUNCH_OPTIONS['load_classic_terrain']) {
        data_load_promises.push(loadScriptAsync(WZ_TERRAIN_PKG_SUBDIR + 'warzone2100-terrain-classic.js'));
      }
      
      Promise.allSettled(data_load_promises)
      .then((values) => {
        var failedRequiredLoad = false;
        for (let i = 0; i < values.length; i++) {
          if (values[i].status != 'fulfilled') {
            if (i < start_optional_promises) {
              // Failed a required promise
              console.error('Failed a required data-file load');
              failedRequiredLoad = true;
            }
          }
        }
        if (failedRequiredLoad) {
          wz_display_loading_error('Failed to load required data file(s)')
          console.error('Failed to load at least one required data file');
          return;
        }
        actuallyStartGame(Module);
      });
    }
      
    function isRunningStandalone() {
        return (window.matchMedia('(display-mode: standalone)').matches);
    }
    
    // Check browser WASM support
    function wasmSupported() {
      try {
        if (typeof WebAssembly === "object" && typeof WebAssembly.instantiate === "function") {
          // Smallest possible WebAssembly module
          const module = new WebAssembly.Module(Uint8Array.of(0x0, 0x61, 0x73, 0x6d, 0x01, 0x00, 0x00, 0x00));
          if (module instanceof WebAssembly.Module)
            return new WebAssembly.Instance(module) instanceof WebAssembly.Instance;
        }
      } catch (e) { }
      return false;
    }

    /* wasm-feature-detect
     https://github.com/GoogleChromeLabs/wasm-feature-detect
     License: License Apache-2.0 */
    !function(e,n){"object"==typeof exports&&"undefined"!=typeof module?module.exports=n():"function"==typeof define&&define.amd?define(n):(e="undefined"!=typeof globalThis?globalThis:e||self).wasmFeatureDetect=n()}(this,(function(){"use strict";return{bigInt:()=>(async e=>{try{return(await WebAssembly.instantiate(e)).instance.exports.b(BigInt(0))===BigInt(0)}catch(e){return!1}})(new Uint8Array([0,97,115,109,1,0,0,0,1,6,1,96,1,126,1,126,3,2,1,0,7,5,1,1,98,0,0,10,6,1,4,0,32,0,11])),bulkMemory:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,5,3,1,0,1,10,14,1,12,0,65,0,65,0,65,0,252,10,0,0,11])),exceptions:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,10,8,1,6,0,6,64,25,11,11])),extendedConst:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,5,3,1,0,1,11,9,1,0,65,1,65,2,106,11,0])),gc:()=>(async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,95,1,120,0])))(),jspi:()=>(async()=>"Suspender"in WebAssembly)(),memory64:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,5,3,1,4,1])),multiMemory:()=>(async()=>{try{return new WebAssembly.Module(new Uint8Array([0,97,115,109,1,0,0,0,5,5,2,0,0,0,0])),!0}catch(e){return!1}})(),multiValue:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,6,1,96,0,2,127,127,3,2,1,0,10,8,1,6,0,65,0,65,0,11])),mutableGlobals:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,2,8,1,1,97,1,98,3,127,1,6,6,1,127,1,65,0,11,7,5,1,1,97,3,1])),referenceTypes:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,10,7,1,5,0,208,112,26,11])),relaxedSimd:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,15,1,13,0,65,1,253,15,65,2,253,15,253,128,2,11])),saturatedFloatToInt:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,10,12,1,10,0,67,0,0,0,0,252,0,26,11])),signExtensions:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,10,8,1,6,0,65,0,192,26,11])),simd:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,10,1,8,0,65,0,253,15,253,98,11])),streamingCompilation:()=>(async()=>"compileStreaming"in WebAssembly)(),tailCall:async()=>WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,10,6,1,4,0,18,0,11])),threads:()=>(async e=>{try{return"undefined"!=typeof MessageChannel&&(new MessageChannel).port1.postMessage(new SharedArrayBuffer(1)),WebAssembly.validate(e)}catch(e){return!1}})(new Uint8Array([0,97,115,109,1,0,0,0,1,4,1,96,0,0,3,2,1,0,5,4,1,3,1,1,10,11,1,9,0,65,0,254,16,2,0,26,11])),typeReflection:()=>(async()=>"Function"in WebAssembly)()}}));
    
    class CustomWZBrowserUnsupportedError extends Error {
      constructor(missingFeatures = [], ...params) {
        // Pass remaining arguments (including vendor specific ones) to parent constructor
        super(...params);

        // Maintains proper stack trace for where our error was thrown (only available on V8)
        if (Error.captureStackTrace) {
          Error.captureStackTrace(this, CustomWZBrowserUnsupportedError);
        }

        this.name = "CustomWZBrowserUnsupportedError";
        // Custom debugging information
        this.missingFeatures = missingFeatures;
      }
    }

    // Check whether the browser supports the basic required functionality to run the webassembly port of WZ
    function checkWZBrowserSupport() {
      return new Promise((resolve, reject) => {
        var missingFeatures = [];
        let hasWASMSupport = wasmSupported();
        if (!hasWASMSupport) {
          missingFeatures.push('WebAssembly');
        }

        // Check WebGL 2.0
        const gl = document.createElement('canvas').getContext('webgl2');
        if (!gl) {
          if (typeof WebGL2RenderingContext !== 'undefined') {
            // Browser appears as thought it might support WebGL, but support might be disabled.
            // Try checking browser settings, and updating your OS and/or video card drivers.
            console.log('Your browser appears to possibly support WebGL2, but support may be disabled.\nMake sure WebGL2 is enabled in your browser settings, and try updating your OS and/or graphics drivers.');
            missingFeatures.push('WebGL2 (disabled?)');
          } else {
            console.log('Your browser has no WebGL2 support. Please try updating to the latest version of a supported browser (ex. Chrome, Edge, Firefox, or Safari).');
            missingFeatures.push('WebGL2');
          }
        } else {
          // Initial test for WebGL2 context succeeded
        }
      
        if (missingFeatures.length > 0) {
          reject(
            new CustomWZBrowserUnsupportedError(missingFeatures, "Unsupported Browser")
          );
          return;
        }

        if (hasWASMSupport) {
          // WebAssembly feature checks
          Promise.all([wasmFeatureDetect.bigInt(), wasmFeatureDetect.bulkMemory(), wasmFeatureDetect.exceptions(), wasmFeatureDetect.saturatedFloatToInt(), wasmFeatureDetect.threads()]).then((values) => {
            if (values.every(element => element === true)) {
              // All required features available
              resolve(true);
            } else {
              var missingWASMFeaturesStr = '';
              if (!values[0]) {
                missingFeatures.push('Wasm:BigInt');
              }
              if (!values[1]) {
                missingFeatures.push('Wasm:BulkMemory');
              }
              if (!values[2]) {
                missingFeatures.push('Wasm:Exceptions');
              }
              if (!values[3]) {
                missingFeatures.push('Wasm:FloatToInt');
              }
              if (!values[4]) {
                missingFeatures.push('Wasm:Threads');
              }
              reject(
                new CustomWZBrowserUnsupportedError(missingFeatures, "Unsupported Browser")
              );
            }
          });
        }
      });
    }
      
    // Service worker functions
    
    function wz_serviceworker_skip_waiting(waiting) {
      wz_block_start_now_button_for_pending_update();
      window.wz_update_pending = true;
      
      console.debug(
        "A new service worker is waiting to be activated: ",
        waiting,
      );
      waiting.addEventListener('statechange', () => {
        if (waiting.state === 'activated') {
          console.debug('Waiting service worker activated - refresh needed');
          //wz_display_update_available_refresh_needed(); // handled by global controllerchange event listener
        } else {
          console.debug('Waiting service worker -> ' + waiting.state);
        }
      });
      waiting.postMessage({type: 'SKIP_WAITING'});
    }
    
    function wz_serviceworker_register() {
      if (new URLSearchParams(window.location.search).has('blocknight')) {
        return;
      }
      if (!('serviceWorker' in navigator)) {
        console.log('serviceWorker not available');
        return;
      }
      if (window.wz_already_registered_serviceworker) {
        console.debug('Ignoring duplicate call to register service worker - already registered this run');
        return;
      }
      try {
        navigator.serviceWorker.register("service-worker.js").then(
          (reg) => {
            console.debug("Service worker registration succeeded:", reg);
            
            if (reg.waiting) {
              wz_serviceworker_skip_waiting(reg.waiting);
              return;
            }
            
            reg.addEventListener('updatefound', () => {
              // A new service worker has appeared in reg.installing
              const newWorker = reg.installing;
              
              wz_block_start_now_button_for_pending_update();
              
              console.debug(
                "A new service worker is being installed:",
                newWorker,
              );

              newWorker.addEventListener('statechange', () => {
                console.debug('New service worker -> ' + newWorker.state);
                if (newWorker.state === 'installed') {
                  if (reg.active) {
                    // There is already an active service worker, so trigger skipWaiting (if game hasn't already started)
                    if (reg.waiting && !window.wz_starting_game) {
                      wz_serviceworker_skip_waiting(reg.waiting);
                    } else {
                      console.log('There is an update waiting - please close all tabs to install');
                    }
                  }
                  else {
                    // The newly-installed service worker will soon become the active one
                  }
                } else if (newWorker.state === 'activated' || newWorker.state === 'redundant') {
                  wz_unblock_start_now_button();
                }
              });
            });
            
            if (isRunningStandalone()) {
              // automatically trigger a run in standalone mode
              startGame();
            }
          },
          (error) => {
            console.warn(`Service worker registration failed: ${error}`);
            // despite the service worker not being installed, auto-start the game if in standalone mode
            if (isRunningStandalone()) {
              startGame();
            }
          },
        );
        window.wz_already_registered_serviceworker = true;
      }
      catch (err) {
        console.error('serviceWorker.register failed:', err);
      }
    }
    
    function wz_serviceworker_register_early_if_possible() {
      // Register the service worker early if either:
      // (a) running standalone
      // (b) there is already a service worker installed
      // (i.e. This basically prevents precaching immediately on first-visit, until the user starts the game - which also triggers service worker install)
      
      const standaloneCheck = (isRunningStandalone()) ? Promise.resolve(true) : Promise.reject(false);
      const existingServiceWorkerCheck = new Promise((resolve, reject) => {
        if (!('serviceWorker' in navigator)) {
          reject(false);
          return;
        }
        navigator.serviceWorker.getRegistration().then((reg) => {
          if (reg) {
            resolve(true);
          } else {
            reject(false);
          }
        });
      });
      
      Promise.any([standaloneCheck, existingServiceWorkerCheck]).then((value) => {
        if (value) {
          console.debug('Registering service worker early');
          wz_serviceworker_register();
        }
      }).catch(() => {
        // ignore
      });
    }

    function wz_initialize_config_build_info() {
      WZ_CONFIG_DIR_SUFFIX = "";
      
      if (!WZ2100_WASM_CURRENT_BUILD_INFO || WZ2100_WASM_CURRENT_BUILD_INFO.constructor != Object) {
        console.error('Failed to load build info');
        window.alert('Failed to load build info');
        return;
      }
      
      var el = document.getElementById('wz-title-badge');
      try {
        if (WZ2100_WASM_CURRENT_BUILD_INFO['gitTag'].length > 0) {
          // On a tag - release build (but possibly an older one, or a pre-release)
          WZ_CONFIG_DIR_SUFFIX = "";
          if (/[\-\_](beta|rc)[\d]*[\/]?$/.test(WZ2100_WASM_CURRENT_BUILD_INFO['gitTag'])) {
            // Is a pre-release
            el.innerText = WZ2100_WASM_CURRENT_BUILD_INFO['gitTag'];
            document.body.classList.add('prerelease');
          } else {
            // Full release
            if (/\/(latest|previous)[\/]?$/.test(WZ_DATA_FILES_URL_SUBDIR) || WZ_DATA_FILES_URL_SUBDIR === '/' || WZ_DATA_FILES_URL_SUBDIR.length === 0) {
              el.innerText = 'Web Edition';
            } else {
              el.innerText = WZ2100_WASM_CURRENT_BUILD_INFO['gitTag'];
            }
          }
        } else if (/^(master|main)$/.test(WZ2100_WASM_CURRENT_BUILD_INFO['gitBranch'])) {
          // Development preview
          if (/\/(dev|development)[\/]?$/.test(WZ_DATA_FILES_URL_SUBDIR)) {
            WZ_CONFIG_DIR_SUFFIX = "-dev";
          }
          document.body.classList.add('dev-preview');
          el.innerText = 'Dev Preview';
        } else if (WZ2100_WASM_CURRENT_BUILD_INFO['gitBranch'].length > 0) {
          document.body.classList.add('branch-build');
          el.innerText = WZ2100_WASM_CURRENT_BUILD_INFO['gitBranch'];
          el.title = WZ2100_WASM_CURRENT_BUILD_INFO['gitBranch'];
        }
      } catch (err) {
        console.error('Processing build info failed:', err);
      }
    }

    function wz_set_options_build_info() {
      if (typeof WZ2100_WASM_CURRENT_BUILD_INFO !== 'undefined') {
        try {
          let version_span = document.getElementById('options_buildinfo_version');
          version_span.textContent = WZ2100_WASM_CURRENT_BUILD_INFO['versionString'];
          let commit_link = document.getElementById('options_buildinfo_commit');
          commit_link.href = "https://github.com/Warzone2100/warzone2100/commit/"+WZ2100_WASM_CURRENT_BUILD_INFO['gitCommit'];
          commit_link.textContent = WZ2100_WASM_CURRENT_BUILD_INFO['gitCommit'].substring(0, 7);
        } catch (err) {
          console.error('Getting build info failed:', err);
        }
      } else {
        console.error('Build info not available?');
      }
    }

    // Initial page startup (once everything is loaded)
    function wz_everything_is_loaded() {
      wz_initialize_config_build_info();
      wz_restore_launch_options();
      wz_set_options_build_info();
      document.getElementById('nav-options-button').disabled = false;
      checkWZBrowserSupport().then((r) => {
        // All required features are available
        wz_display_launch_game_msg();
        try {
          // Register service worker early if possible / needed
          wz_serviceworker_register_early_if_possible();
        } catch (err) {
          console.warn('Failed to check / attempt early service worker registration:', err);
        }
      }).catch((err) => {
        var missingFeatures = [];
        if (err instanceof CustomWZBrowserUnsupportedError) {
          missingFeatures = err.missingFeatures;
        }
        wz_display_unsupported_browser_msg(missingFeatures);
      });
    }

    // window.onload:
    window.addEventListener('load', () => {
      // Disable PWA install prompts on desktop (if needed)
      wz_handle_desktop_pwa_installable();
      // Detect when everything - including async scripts - is loaded
      var everythingLoadedTimer = setInterval(function() {
        if (/loaded|complete/.test(document.readyState)) {
          clearInterval(everythingLoadedTimer);
          wz_everything_is_loaded();
        }
      }, 10);
    });
    
    function wz_expected_content_length(file, contentLength) {
      // The content-length header may be missing or smaller than the received content (for example, when compressing before transmitting)
      if (file.endsWith("warzone2100.wasm")) {
        // The main .wasm file - just hard-code at least 10 MB for now
        return Math.max((contentLength) ? contentLength : 0, 10 * 1024 * 1024);
      } else {
        if (!contentLength) { return 5 * 1024 * 1024; } // use a default of 5MB (to show some sort of progress)
        return contentLength;
      }
    }
  
    // Monkeypatch WebAssembly downloading to have a progress bar
    // inspired from: https://github.com/WordPress/wordpress-playground/pull/46 (but modified)
    function monkeyPatchWASMInst(progressFun) {
      const _instantiateStreaming = WebAssembly.instantiateStreaming;
      WebAssembly.instantiateStreaming = (response, ...args) => {
        const file = response.url.substring(
          new URL(response.url).origin.length + 1
        );
        const contentLength = response.headers.get("content-length");
        let total = wz_expected_content_length(file, parseInt(contentLength, 10));
        
        const reportingResponse = new Response(
          new ReadableStream({
            async start(controller) {
              const reader = response.clone().body.getReader();
              let loaded = 0;
              for (; ;) {
                const { done, value } = await reader.read();
                if (done) {
                  progressFun(file, loaded, loaded);
                  break;
                }
                loaded += value.byteLength;
                progressFun(file, loaded, total);
                controller.enqueue(value);
              }
              controller.close();
            }
          },
            {
              status: response.status,
              statusText: response.statusText
            }
          )
        );
        for (const pair of response.headers.entries()) {
          reportingResponse.headers.set(pair[0], pair[1]);
        }

        return _instantiateStreaming(reportingResponse, ...args);
      }
    }
    monkeyPatchWASMInst((file, done, total) => {
      let percent = ((done/total)*100).toFixed(2);
      let mib = (done/1024**2).toFixed(2);
      progressElement.value = (done / 1024);
      if (done <= total) {
        statusElement.innerHTML = `Downloading app: ${percent}% (${mib}MiB)`;
        progressElement.max = (total / 1024);
      } else {
        statusElement.innerHTML = `Downloading app: ... (${mib}MiB)`;
        progressElement.max = (done / 1024);
      }
      progressElement.hidden = false;
    });
    
    function wz_js_handle_app_exit() {
      try { window.__warzoneTowersWaves?.engineExited?.(); } catch (_) {}
      document.getElementById('emscripten_container').style.display = 'none';
      document.getElementById('viewLogsLink').style.display = (shouldSaveErrors && errorLog.length > 0) ? 'block' : 'none';
      document.getElementById('post-exit').style.display = 'block';
      document.getElementById('footer').style.display = 'block';
      document.getElementById('nav-options-button').disabled = false;
    }
    
    window.addEventListener('unhandledrejection', function(event) {
      const reason = event.reason;
      const detail = reason && reason.stack ? reason.stack : String(reason);
      window.__blockNightLastUnhandledRejection = detail;
      console.error('BLOCK NIGHT unhandled rejection:', detail);
    });

    window.onerror = function(event, source, line, column, error) {
      const detail = error && error.stack ? error.stack : String(error || event);
      window.__blockNightLastWindowError = { event: String(event), source, line, column, detail };
      console.error('BLOCK NIGHT window error:', source, line, column, detail);
      progressElement.hidden = true;
      statusElement.innerHTML = 'Exception thrown, see JavaScript console';
      if (LaunchedModule) {
        LaunchedModule.setStatus = function(text) {
          if (text) console.log('[post-exception status] ' + text);
        };
      }
      if (!LaunchedModule || !LaunchedModule.hasOwnProperty('calledRun') || !LaunchedModule.calledRun
          || !LaunchedModule.hasOwnProperty('wzEncounteredPostRun') || !LaunchedModule.wzEncounteredPostRun) {
        wz_display_loading_error(event);
      }
      else {
        wz_display_runtime_error(event);
      }
    };
    
    // Best-effort attempt to detect whether the desktop full version might be available for the current platform
    if (/(windows|macos|linux)/.test(WZ_BROWSER_PLATFORM)) {
      // display the footer notice even in standalone mode
      document.getElementById('full-version-footer-notice').classList.remove('hide-on-standalone');
    }
  