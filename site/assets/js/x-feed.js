// Direct links and local highlights are available even if X never loads.
const feed = document.querySelector(".x-feed");
const button = feed.querySelector("button");
const message = feed.querySelector('[role="status"]');
const posts = [...feed.querySelectorAll("[data-post-id]")];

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

// Each post can finish independently. Discard a late widget if it timed out.
async function embed(post, ready) {
  const target = document.createElement("div");
  post.append(target);
  post.hidden = false;
  let timer;
  try {
    const render = ready.then(({ widgets }) => {
      if (!target.isConnected) return;
      return widgets.createTweet(post.dataset.postId, target, {
        conversation: "none",
        dnt: true,
        align: "center",
      });
    });
    const timeout = new Promise((_, reject) => {
      timer = setTimeout(() => reject(new Error("X timed out")), 6500);
    });
    const widget = await Promise.race([render, timeout]);
    if (!widget || !target.offsetHeight) throw new Error("Post unavailable");
  } catch {
    target.remove();
    post.hidden = true;
  } finally {
    clearTimeout(timer);
  }
}

function setExpanded(open) {
  for (const post of posts) post.hidden = !open || !post.firstChild;
  button.setAttribute("aria-expanded", String(open));
  button.textContent = open ? "Hide posts" : "Show posts";
}

button.addEventListener("click", async () => {
  if (posts.some((post) => post.firstChild)) {
    setExpanded(button.getAttribute("aria-expanded") !== "true");
    return;
  }
  button.disabled = true;
  message.textContent = "Loading posts from X…";
  const ready = loadWidgets();
  await Promise.all(posts.map((post) => embed(post, ready)));
  const loaded = posts.filter((post) => post.firstChild).length;
  button.disabled = false;
  if (!loaded) {
    button.hidden = true;
    message.textContent = "Use the titles below to open the posts on X.";
  } else {
    setExpanded(true);
    message.textContent = loaded === posts.length ? "" : "Some posts are only available on X.";
  }
});

if (posts.length) {
  button.setAttribute("aria-controls", posts.map((post) => post.id).join(" "));
  button.hidden = false;
}
