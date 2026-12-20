// Live character counter for the comments box + auto-hide flash messages.
const comments = document.getElementById("comments");
const count = document.getElementById("count");
if (comments && count) {
  comments.addEventListener("input", () => { count.textContent = comments.value.length; });
}
setTimeout(() => document.querySelectorAll(".alert").forEach(a => a.remove()), 5000);
