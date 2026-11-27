
    const nativeRuntime = document.createElement('script');
    nativeRuntime.async = true;
    nativeRuntime.src = (WZ_MAZE_ESCORT ? 'escort/' : '') + 'warzone2100-towers-052.js';
    document.head.append(nativeRuntime);
  