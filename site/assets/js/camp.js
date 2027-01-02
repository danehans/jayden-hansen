// Keep normal YouTube and film room links available without scripts and in new tabs.
(() => {
  const player = document.querySelector(".camp-player");
  const dialog = player.closest("dialog");
  const plainClick = (e) => !(e.ctrlKey || e.metaKey || e.shiftKey || e.altKey);
  const fallback = player.querySelector('a[target="_blank"]');
  const fullVideo = fallback.href;
  let api, controls;

  // Load the API on the first drill click so timestamps reuse the same stream.
  function connect(frame) {
    if (controls) return controls;
    api ??= new Promise((resolve, reject) => {
      if (window.YT?.Player) return resolve();
      window.onYouTubeIframeAPIReady = resolve;
      const script = document.createElement("script");
      script.src = "https://www.youtube.com/iframe_api";
      script.onerror = reject;
      document.head.append(script);
    });
    controls = api.then(() => new Promise((resolve, reject) => {
      if (!frame.isConnected) return reject();
      new YT.Player(frame, {
        events: { onReady: (event) => resolve(event.target), onError: reject },
      });
    }));
    return controls;
  }

  if (dialog && dialog.showModal) {
    const link = document.querySelector('a[href$="/film/#elite-11"]');
    link.setAttribute("aria-haspopup", "dialog");
    link.addEventListener("click", (event) => {
      if (!plainClick(event)) return;
      event.preventDefault();
      const frame = document.createElement("iframe");
      frame.className = "video-frame";
      frame.title = player.dataset.title;
      frame.referrerPolicy = "strict-origin-when-cross-origin";
      frame.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      frame.allowFullscreen = true;
      frame.src = "https://www.youtube-nocookie.com/embed/" + player.dataset.videoId
        + "?autoplay=1&playsinline=1&enablejsapi=1&origin=" + encodeURIComponent(location.origin);
      fallback.href = fullVideo;
      player.prepend(frame);
      dialog.showModal();
    });
    dialog.addEventListener("close", () => {
      controls?.then((video) => video.destroy()).catch(() => {});
      controls = undefined;
      player.querySelector("iframe")?.remove();
    });
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
  }

  player.querySelectorAll("a[data-start]").forEach((link) => {
    link.addEventListener("click", async (event) => {
      const frame = player.querySelector("iframe");
      if (!frame || !plainClick(event)) return;
      event.preventDefault();
      fallback.href = link.href;
      frame.scrollIntoView({ block: "nearest" });
      // A blocked API must not leave the timestamp links unusable.
      const timeout = new Promise((_, reject) => setTimeout(reject, 5000));
      try {
        const video = await Promise.race([connect(frame), timeout]);
        if (!frame.isConnected) return;
        video.seekTo(Number(link.dataset.start), true);
        video.playVideo();
      } catch {
        if (frame.isConnected) location.assign(link.href);
      }
    });
  });
})();
