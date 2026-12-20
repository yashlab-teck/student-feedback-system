// Live character counter for the comments box + auto-hide flash messages.
const comments = document.getElementById("comments");
const count = document.getElementById("count");
if (comments && count) {
  comments.addEventListener("input", () => { count.textContent = comments.value.length; });
}
setTimeout(() => document.querySelectorAll(".alert").forEach(a => a.remove()), 5000);
// Show / hide password toggle
document.querySelectorAll(".pw-toggle").forEach(btn => {
  btn.addEventListener("click", () => {
    const input = btn.parentElement.querySelector("input");
    const show = input.type === "password";
    input.type = show ? "text" : "password";
    btn.textContent = show ? "🙈" : "👁️";
    btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
  });
});