let token = "";
const $ = (id) => document.getElementById(id);

async function api(path, body) {
  const response = await fetch(path, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

// نستعمل textContent حتى لا يُنفَّذ أي نص مدخل ككود
function fill(tableId, rows, keys) {
  $(tableId).replaceChildren(...rows.map((row) => {
    const tr = document.createElement("tr");
    keys.forEach((key) => { tr.insertCell().textContent = row[key]; });
    return tr;
  }));
}

async function load() {
  fill("customers", await api("/api/customers"), ["name", "phone"]);
  fill("products", await api("/api/products"), ["name", "price", "stock"]);
}

function onSubmit(formId, handler) {
  $(formId).addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.target;
    try {
      await handler(Object.fromEntries(new FormData(form)));
      form.reset();
    } catch (error) {
      $("message").textContent = error.message;
    }
  });
}

onSubmit("login", async (values) => {
  token = (await api("/api/login", values)).token;
  $("login").hidden = true;
  $("app").hidden = false;
  $("message").textContent = "";
  await load();
});

onSubmit("customer", async (values) => {
  $("message").textContent = (await api("/api/customers", values)).message;
  await load();
});
