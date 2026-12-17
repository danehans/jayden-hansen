// The links still open the full photographs if dialogs or scripts are unavailable.
const viewer = document.getElementById("viewer");
if (viewer && viewer.showModal) {
  const photo = document.createElement("img");
  const caption = viewer.querySelector("#photo-caption");
  document.querySelectorAll(".photos a").forEach((link) => {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)
        return;
      event.preventDefault();
      if (!photo.isConnected) viewer.prepend(photo);
      photo.src = link.href;
      photo.alt = link.querySelector("img").alt;
      caption.textContent = link.nextElementSibling.textContent;
      viewer.showModal();
    });
  });
  viewer
    .querySelector("button")
    .addEventListener("click", () => viewer.close());
  viewer.addEventListener("click", (event) => {
    if (event.target === viewer) viewer.close();
  });
}
