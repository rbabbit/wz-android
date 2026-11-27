
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.addEventListener('controllerchange', () => {
        // This fires when the service worker controlling this page
        // changes, eg a new worker has skipped waiting and become
        // the new active worker.
        console.debug('serviceWorker: controllerchange');
        window.wz_update_pending = true;
        if (!window.wz_starting_game) {
          // Start Game button hasn't been clicked yet - prompt to refresh to ensure the latest content is loaded
          wz_display_update_available_refresh_needed();
        }
      });
    }
  