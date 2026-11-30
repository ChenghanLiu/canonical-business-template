const count = document.querySelector('#count');
const button = document.querySelector('button');
async function refresh() {
  count.textContent = (await (await fetch('/api/counter')).json()).count;
}
button.addEventListener('click', async () => {
  button.disabled = true;
  try {
    await fetch('/api/counter', { method: 'POST' });
    await refresh();
  } finally {
    button.disabled = false;
  }
});
refresh();
