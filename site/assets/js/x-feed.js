// Keep the profile link usable without JavaScript or access to X.
const feed = document.querySelector(".x-feed");
const button = feed.querySelector("button");
const message = feed.querySelector('[role="status"]');
const timeline = feed.querySelector("#x-timeline");

function loadWidgets() {
  return new Promise((resolve, reject) => {
    if (window.twttr?.widgets) return resolve(window.twttr);
    const script = document.createElement("script");
    script.src = "https://platform.twitter.com/widgets.js";
    script.referrerPolicy = "no-referrer";
    script.onerror = reject;
    script.onload = () => {
      if (window.twttr?.ready) window.twttr.ready(resolve);
      else reject(new Error("X widgets unavailable"));
    };
    document.head.append(script);
  });
}

async function showPosts() {
  button.disabled = true;
  message.textContent = "Loading posts from X…";
  const target = document.createElement("div");
  timeline.replaceChildren(target);
  timeline.hidden = false;
  button.setAttribute("aria-expanded", "true");

  // X can leave a zero-height iframe and a pending promise when rate limited.
  let timer;
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error("X timed out")), 8000);
  });
  try {
    const render = loadWidgets().then(({ widgets }) => {
      if (!target.isConnected) return;
      return widgets.createTimeline(
        { sourceType: "profile", screenName: feed.dataset.handle },
        target,
        { height: 520, theme: "light", dnt: true },
      );
    });
    await Promise.race([render, timeout]);
    if (!target.offsetHeight) throw new Error("No timeline rendered");
    message.textContent = "";
    button.textContent = "Hide posts";
  } catch {
    timeline.replaceChildren();
    timeline.hidden = true;
    button.setAttribute("aria-expanded", "false");
    button.textContent = "Try again";
    message.textContent = "Posts couldn’t load here. You can still open my profile on X.";
  } finally {
    clearTimeout(timer);
    button.disabled = false;
  }
}

button.addEventListener("click", () => {
  if (!timeline.firstChild) return showPosts();
  timeline.hidden = !timeline.hidden;
  button.setAttribute("aria-expanded", String(!timeline.hidden));
  button.textContent = timeline.hidden ? "Show posts" : "Hide posts";
});
button.hidden = false;
