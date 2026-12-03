const API_BASE = "http://127.0.0.1:8000";

const viewTitles = {
  products: "商品管理",
  customers: "客戶管理",
  suppliers: "供應商管理",
  inventory: "庫存查詢",
  salesOrders: "銷售單",
  purchaseOrders: "採購單",
  reports: "報表中心",
};

const state = {
  activeView: "products",
  orderPartners: [],
  orderProducts: [],
  productSearchOptions: [],
};

function qs(selector) {
  return document.querySelector(selector);
}

function qsa(selector) {
  return [...document.querySelectorAll(selector)];
}

let toastTimer;

function showToast(message) {
  const toast = qs("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toast.classList.remove("show"), 4500);
}

function setStatus(message, type = "") {
  const status = qs("#apiStatus");
  status.textContent = message;
  status.className = `api-status ${type}`.trim();
}

function buildUrl(path, params = {}) {
  const url = new URL(`${API_BASE}${path}`);
  Object.entries(params).forEach(([key, value]) => {
    if (value !== "" && value !== null && value !== undefined) {
      url.searchParams.set(key, value);
    }
  });
  return url;
}

async function request(path, params = {}, options = {}) {
  let response;
  try {
    response = await fetch(buildUrl(path, params), options);
  } catch (error) {
    setStatus("API 未連線", "error");
    throw new Error("無法取得後端回應，請確認後端是否正常運作，再重新查詢資料");
  }
  const payload = await response.json();

  if (!payload.success) {
    throw new Error(payload.message || "操作失敗");
  }

  setStatus("API 已連線", "ok");
  return payload.data;
}

function formatMoney(value) {
  const amount = Number(value || 0);
  return amount.toLocaleString("zh-TW", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

function formatDate(value) {
  if (!value) return "";
  return String(value).replace("T", " ").slice(0, 19);
}

function renderRows(tbodySelector, rows, columns) {
  const tbody = qs(tbodySelector);
  const actions = { "#productsTable": "編輯", "#customersTable": "編輯", "#suppliersTable": "編輯", "#ordersTable": "查看明細", "#recordsTable": "查看明細" };
  const actionLabel = actions[tbodySelector];
  tbody.innerHTML = "";
  const headers = tbody.closest("table").querySelectorAll("thead th");
  columns.forEach((column, index) => headers[index]?.classList.toggle("numeric", Boolean(column.numeric)));

  if (!rows.length) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = columns.length + (actionLabel ? 1 : 0);
    cell.textContent = "目前沒有資料";
    row.appendChild(cell);
    tbody.appendChild(row);
    return;
  }

  rows.forEach((item) => {
    const row = document.createElement("tr");
    if (actionLabel) {
      row.classList.add("clickable-row");
      row.tabIndex = 0;
      const open = () => openRow(tbodySelector, item);
      row.addEventListener("click", open);
      row.addEventListener("keydown", (event) => { if (event.key === "Enter" && event.target === row) open(); });
    }
    columns.forEach((column) => {
      const cell = document.createElement("td");
      const value = typeof column.value === "function" ? column.value(item) : item[column.value];
      cell.textContent = value ?? "";
      if (column.numeric) cell.classList.add("numeric");
      row.appendChild(cell);
    });
    if (actionLabel) {
      const cell = document.createElement("td"), button = document.createElement("button");
      button.type = "button";
      button.className = "row-action";
      button.textContent = actionLabel;
      button.addEventListener("click", (event) => { event.stopPropagation(); openRow(tbodySelector, item); });
      cell.appendChild(button);
      row.appendChild(cell);
    }
    tbody.appendChild(row);
  });
}

async function loadProducts() {
  try {
    const entered = qs("#productKeyword").value.trim();
    if (entered && !state.productSearchOptions.length) await loadProductSearchOptions();
    const selected = state.productSearchOptions.find((item) => productOption(item) === entered || String(item.product_id) === entered);
    const products = await request("/products", {
      keyword: selected ? selected.product_code : entered,
      category: qs("#productCategory").value,
    });
    renderRows("#productsTable", selected ? products.filter((item) => item.product_id === selected.product_id) : products, [
      { value: "product_id" },
      { value: "product_code" },
      { value: "product_name" },
      { value: "category" },
      { value: (item) => formatMoney(item.price), numeric: true },
      { value: "quantity", numeric: true },
    ]);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

async function loadProductSearchOptions() {
  const products = await request("/products");
  state.productSearchOptions = products;
  qs("#productSearchOptions").replaceChildren(...products.map((item) => new Option("", productOption(item))));
}

async function loadCustomers() {
  try {
    const customers = await request("/customers", {
      keyword: qs("#customerKeyword").value.trim(),
    });
    renderRows("#customersTable", customers, [
      { value: "customer_id" },
      { value: "customer_name" },
      { value: "contact_person" },
      { value: "phone" },
      { value: "city" },
    ]);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

async function loadSuppliers() {
  try {
    const suppliers = await request("/suppliers", {
      keyword: qs("#supplierKeyword").value.trim(),
    });
    renderRows("#suppliersTable", suppliers, [
      { value: "supplier_id" },
      { value: "supplier_name" },
      { value: "contact_person" },
      { value: "phone" },
      { value: "city" },
    ]);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

async function loadInventory() {
  try {
    const inventory = await request("/inventory");
    renderRows("#inventoryTable", inventory, [
      { value: "product_id" },
      { value: "product_code" },
      { value: "product_name" },
      { value: "category" },
      { value: "quantity", numeric: true },
      { value: "stock_status" },
    ]);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

async function loadLowStock() {
  try {
    const lowStock = await request("/inventory/low-stock", {
      threshold: qs("#lowStockThreshold").value,
    });
    renderRows("#inventoryTable", lowStock, [
      { value: "product_id" },
      { value: "product_code" },
      { value: "product_name" },
      { value: "category" },
      { value: "quantity", numeric: true },
      { value: () => "低庫存" },
    ]);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

async function loadRecords() {
  try {
    const products = await loadRecordProductOptions();
    const keyword = qs("#recordProductId").value.trim();
    let productId = "";
    if (keyword) {
      const exact = products.find((item) => productOption(item) === keyword || String(item.product_id) === keyword || item.product_code.toLowerCase() === keyword.toLowerCase());
      const matches = exact ? [exact] : products.filter((item) => item.product_name.toLowerCase().includes(keyword.toLowerCase()) || item.product_code.toLowerCase().includes(keyword.toLowerCase()));
      if (!matches.length) { showToast("找不到符合的商品，請確認名稱或編號"); return; }
      if (matches.length > 1) { showToast("找到多個商品，請從下拉選單選擇"); return; }
      productId = matches[0].product_id;
    }
    const records = await request("/inventory/records", {
      product_id: productId,
      change_type: qs("#recordChangeType").value,
      start_date: qs("#recordStart").value,
      end_date: qs("#recordEnd").value,
    });
    renderRows("#recordsTable", records, [
      { value: "inventory_record_id" },
      { value: "product_id" },
      { value: "product_name" },
      { value: (item) => formatDate(item.record_time) },
      { value: "change_type" },
      { value: "change_quantity", numeric: true },
    ]);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

async function loadRecordProductOptions() {
  const products = await request("/products");
  qs("#recordProductOptions").replaceChildren(...products.map((item) => new Option("", productOption(item))));
  return products;
}

async function loadPurchaseOrders() {
  try {
    state.orderType = "purchase";
    const filters = await orderFilters("purchase");
    if (state.activeView !== "purchaseOrders") return;
    const orders = await request("/purchase-orders", filters);
    if (state.activeView !== "purchaseOrders") return;
    renderRows("#ordersTable", orders, [
      { value: "purchase_order_id" },
      { value: (item) => formatDate(item.purchase_date) },
      { value: "supplier_name" },
      { value: "status" },
      { value: "payment_method" },
      { value: (item) => formatMoney(item.total_amount), numeric: true },
    ]);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

async function loadSalesOrders() {
  try {
    state.orderType = "sales";
    const filters = await orderFilters("sales");
    if (state.activeView !== "salesOrders") return;
    const orders = await request("/sales-orders", filters);
    if (state.activeView !== "salesOrders") return;
    renderRows("#ordersTable", orders, [
      { value: "sales_order_id" },
      { value: (item) => formatDate(item.sales_date) },
      { value: "customer_name" },
      { value: "status" },
      { value: "payment_method" },
      { value: (item) => formatMoney(item.total_amount), numeric: true },
    ]);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

async function loadReport(reportName) {
  try {
    const params = reportName === "top-sales-products" ? { limit: qs("#reportLimit").value } : reportName === "low-stock" ? { threshold: qs("#reportThreshold").value } : {};
    const data = await request(`/reports/${reportName}`, params);
    renderReport(data);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

function switchView(viewName) {
  state.activeView = viewName;
  const isOrderView = viewName === "salesOrders" || viewName === "purchaseOrders";
  qsa(".nav-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === viewName);
  });
  qsa(".view").forEach((view) => {
    view.classList.toggle("active", view.id === (isOrderView ? "ordersView" : `${viewName}View`));
  });
  qs("#viewTitle").textContent = viewTitles[viewName];
  if (isOrderView) {
    const purchase = viewName === "purchaseOrders";
    state.orderType = purchase ? "purchase" : "sales";
    qs("#orderPartnerLabel").textContent = purchase ? "供應商" : "客戶";
    qs("#orderFilterPartnerOptions").replaceChildren();
    ["#orderPartner", "#orderStatus", "#orderStart", "#orderEnd"].forEach((selector) => { qs(selector).value = ""; });
    qs("#loadPurchaseOrders").hidden = !purchase;
    qs("#loadSalesOrders").hidden = purchase;
    qs("#orderListTab").textContent = purchase ? "查詢採購單" : "查詢銷售單";
    qs("#orderCreateTab").textContent = purchase ? "新增採購單" : "新增銷售單";
    qs("#orderCreateTitle").textContent = qs("#orderCreateTab").textContent;
    qs("#orderCreatePartnerLabel").textContent = purchase ? "供應商" : "客戶";
    state.orderPartners = [];
    state.orderProducts = [];
    qs("#orderPartnerOptions").replaceChildren();
    qs("#orderProductOptions").replaceChildren();
    qs("#orderCreateForm").reset();
    qs("#orderCreateItems").replaceChildren();
    addOrderItem();
    qs("#orderCreateError").textContent = "";
    showOrderPanel("list");
    qs("#ordersTable").replaceChildren();
    if (purchase) loadPurchaseOrders(); else loadSalesOrders();
  }
}

function bindEvents() {
  setupActions();
  qsa(".nav-button").forEach((button) => {
    button.addEventListener("click", () => switchView(button.dataset.view));
  });

  qs("#loadProducts").addEventListener("click", loadProducts);
  qs("#productKeyword").addEventListener("focus", () => loadProductSearchOptions().catch((error) => showToast(error.message)));
  qs("#productKeyword").addEventListener("keydown", (event) => { if (event.key === "Enter" && !event.isComposing) { event.preventDefault(); loadProducts(); } });
  qs("#clearProducts").addEventListener("click", () => { qs("#productKeyword").value = ""; qs("#productCategory").value = ""; loadProducts(); });
  qs("#loadCustomers").addEventListener("click", loadCustomers);
  qs("#loadSuppliers").addEventListener("click", loadSuppliers);
  qs("#loadInventory").addEventListener("click", loadInventory);
  qs("#loadLowStock").addEventListener("click", loadLowStock);
  qs("#loadRecords").addEventListener("click", loadRecords);
  qs("#recordProductId").addEventListener("focus", () => loadRecordProductOptions().catch((error) => showToast(error.message)));
  qs("#loadPurchaseOrders").addEventListener("click", loadPurchaseOrders);
  qs("#loadSalesOrders").addEventListener("click", loadSalesOrders);
  qs("#orderPartner").addEventListener("focus", () => loadOrderFilterPartners(state.orderType).catch((error) => showToast(error.message)));

  qsa("[data-report]").forEach((button) => {
    button.addEventListener("click", () => loadReport(button.dataset.report));
  });
}

async function loadOrderFilterPartners(type) {
  const purchase = type === "purchase";
  const partners = await request(purchase ? "/suppliers" : "/customers");
  if (state.orderType === type) qs("#orderFilterPartnerOptions").replaceChildren(...partners.map((item) => new Option("", partnerOption(item, purchase))));
  return partners;
}

async function orderFilters(type) {
  const purchase = type === "purchase", keyword = qs("#orderPartner").value.trim();
  let partnerId = "";
  if (keyword) {
    const partners = await loadOrderFilterPartners(type);
    const idKey = purchase ? "supplier_id" : "customer_id", nameKey = purchase ? "supplier_name" : "customer_name";
    const exact = partners.find((item) => partnerOption(item, purchase) === keyword || String(item[idKey]) === keyword);
    const matches = exact ? [exact] : partners.filter((item) => item[nameKey].toLowerCase().includes(keyword.toLowerCase()));
    if (!matches.length) throw new Error(`找不到符合的${purchase ? "供應商" : "客戶"}`);
    if (matches.length > 1) throw new Error("找到多筆資料，請從下拉選單選擇");
    partnerId = matches[0][idKey];
  }
  return { [purchase ? "supplier_id" : "customer_id"]: partnerId, status: qs("#orderStatus").value, start_date: qs("#orderStart").value, end_date: qs("#orderEnd").value };
}

async function send(path, method, data) {
  return request(path, {}, { method, headers: { "Content-Type": "application/json" }, ...(data === undefined ? {} : { body: JSON.stringify(data) }) });
}

function confirmOrderCancellation(message) {
  const box = qs("#confirmDialog");
  qs("#confirmTitle").textContent = "確認取消訂單";
  qs("#confirmMessage").textContent = message;
  box.returnValue = "cancel";
  return new Promise((resolve) => {
    box.addEventListener("close", () => resolve(box.returnValue === "confirm"), { once: true });
    box.showModal();
  });
}

function dialog(title, fields, submit, extra) {
  const form = qs("#editorForm"), container = qs("#dialogFields");
  qs("#dialogTitle").textContent = title;
  qs("#dialogError").textContent = "";
  container.replaceChildren();
  fields.forEach((field) => {
    const label = document.createElement("label");
    label.textContent = field.label;
    const input = document.createElement(field.options ? "select" : "input");
    input.name = field.name;
    if (field.options) field.options.forEach((value) => input.add(new Option(value, value)));
    else { input.type = field.type || "text"; if (field.min !== undefined) input.min = field.min; if (field.step) input.step = field.step; }
    input.required = !!field.required;
    if (field.value !== undefined && field.value !== null) input.value = field.value;
    label.appendChild(input);
    container.appendChild(label);
  });
  if (extra) extra(container);
  qs("#dialogSave").hidden = !submit;
  form.onsubmit = async (event) => {
    event.preventDefault();
    try { await submit(new FormData(form), container); qs("#editorDialog").close(); showToast("操作成功"); }
    catch (error) { qs("#dialogError").textContent = error.message; }
  };
  qs("#editorDialog").showModal();
}

function partnerFields(item, kind) {
  return [
    { name: "name", label: "名稱", required: true, value: item?.[`${kind}_name`] },
    { name: "contact_person", label: "聯絡人", required: true, value: item?.contact_person },
    { name: "phone", label: "電話", required: true, value: item?.phone },
    { name: "email", label: "電子郵件", type: "email", value: item?.email },
    { name: "city", label: "城市", value: item?.city },
    { name: "address", label: "地址", value: item?.address },
  ];
}

function productEditor(item) {
  const fields = [
    ...(!item ? [{ name: "product_code", label: "商品編號", required: true }] : []),
    { name: "product_name", label: "商品名稱", required: true, value: item?.product_name },
    { name: "category", label: "類別", options: ["文具", "收納", "生活用品"], value: item?.category },
    { name: "price", label: "單價", type: "number", min: 0, step: "0.01", required: true, value: item?.price },
  ];
  dialog(item ? "編輯商品" : "新增商品", fields, async (data) => {
    await send(item ? `/products/${item.product_id}` : "/products", item ? "PUT" : "POST", Object.fromEntries(data));
    await Promise.all([loadProducts(), loadInventory()]);
  }, item ? (container) => addDelete(container, `/products/${item.product_id}`, "商品", loadProducts) : null);
}

function addDelete(container, path, name, refresh) {
  const button = document.createElement("button");
  button.type = "button"; button.className = "danger-button"; button.textContent = `刪除${name}`;
  button.onclick = async () => {
    if (!confirm(`確定要刪除${name}嗎？`)) return;
    try { await send(path, "DELETE"); qs("#editorDialog").close(); showToast("刪除成功"); await refresh(); }
    catch (error) { qs("#dialogError").textContent = error.message; }
  };
  container.appendChild(button);
}

function partnerEditor(kind, item) {
  const name = kind === "customer" ? "客戶" : "供應商", path = kind === "customer" ? "/customers" : "/suppliers";
  const refresh = kind === "customer" ? loadCustomers : loadSuppliers;
  dialog(`${item ? "編輯" : "新增"}${name}`, partnerFields(item, kind), async (data) => {
    const values = Object.fromEntries(data); ["email", "city", "address"].forEach((key) => { if (!values[key]) values[key] = null; });
    await send(item ? `${path}/${item[`${kind}_id`]}` : path, item ? "PUT" : "POST", values); await refresh();
  }, item ? (container) => addDelete(container, `${path}/${item[`${kind}_id`]}`, name, refresh) : null);
}

function showOrderPanel(panel) {
  const isList = panel === "list";
  qs("#orderListPanel").hidden = !isList;
  qs("#orderCreatePanel").hidden = isList;
  [["#orderListTab", isList], ["#orderCreateTab", !isList]].forEach(([selector, active]) => {
    qs(selector).classList.toggle("active", active);
    qs(selector).setAttribute("aria-selected", String(active));
  });
}

function addOrderItem() {
  const list = qs("#orderCreateItems"), row = document.createElement("div");
  row.className = "order-item";
  row.innerHTML = '<input data-product type="text" list="orderProductOptions" placeholder="搜尋商品名稱或編號" aria-label="商品" autocomplete="off" required><input data-quantity type="number" min="1" placeholder="數量" aria-label="數量" required><input data-price type="number" min="0" step="0.01" placeholder="單價（可留空）" aria-label="單價"><button type="button" class="secondary-button" aria-label="移除此明細">移除</button>';
  row.querySelector("button").onclick = () => { if (list.children.length > 1) row.remove(); };
  list.appendChild(row);
}

function productOption(product) {
  return `${product.product_id} - ${product.product_code} - ${product.product_name}`;
}

function partnerOption(item, purchase) {
  return purchase ? `${item.supplier_id} - ${item.supplier_name}` : `${item.customer_id} - ${item.customer_name}`;
}

async function loadOrderOptions() {
  const purchase = state.orderType === "purchase", view = state.activeView;
  try {
    const [partners, products] = await Promise.all([request(purchase ? "/suppliers" : "/customers"), request("/products")]);
    if (state.activeView !== view) return;
    state.orderPartners = partners;
    state.orderProducts = products;
    qs("#orderPartnerOptions").replaceChildren(...partners.map((item) => new Option("", partnerOption(item, purchase))));
    qs("#orderProductOptions").replaceChildren(...products.map((item) => new Option("", productOption(item))));
    qs("#orderCreateError").textContent = "";
  } catch (error) {
    if (state.activeView === view) qs("#orderCreateError").textContent = `無法載入選項：${error.message}`;
  }
}

async function submitOrder(event) {
  event.preventDefault();
  const purchase = state.orderType === "purchase", partner = purchase ? "supplier_id" : "customer_id", path = purchase ? "/purchase-orders" : "/sales-orders";
  const selectedPartner = state.orderPartners.find((item) => partnerOption(item, purchase) === qs("#orderCreatePartner").value);
  const items = [...qs("#orderCreateItems").querySelectorAll(".order-item")].map((row) => ({ product_id: state.orderProducts.find((item) => productOption(item) === row.querySelector("[data-product]").value)?.product_id, quantity: Number(row.querySelector("[data-quantity]").value), price: row.querySelector("[data-price]").value === "" ? null : Number(row.querySelector("[data-price]").value) }));
  const button = event.submitter;
  button.disabled = true;
  qs("#orderCreateError").textContent = "";
  try {
    if (!selectedPartner) throw new Error(`請從選單選擇${purchase ? "供應商" : "客戶"}`);
    if (items.some((item) => !item.product_id)) throw new Error("請從選單選擇商品");
    await send(path, "POST", { [partner]: selectedPartner[partner], payment_method: qs("#orderCreatePayment").value, status: "已完成", items });
    qs("#orderCreateForm").reset();
    qs("#orderCreateItems").replaceChildren();
    addOrderItem();
    showToast("訂單建立成功");
    showOrderPanel("list");
    await Promise.all([purchase ? loadPurchaseOrders() : loadSalesOrders(), loadInventory(), loadRecords(), loadProducts()]);
  } catch (error) { qs("#orderCreateError").textContent = error.message; }
  finally { button.disabled = false; }
}

async function openRow(table, item) {
  try {
    if (table === "#productsTable") return productEditor(await request(`/products/${item.product_id}`));
    if (table === "#customersTable") return partnerEditor("customer", await request(`/customers/${item.customer_id}`));
    if (table === "#suppliersTable") return partnerEditor("supplier", await request(`/suppliers/${item.supplier_id}`));
    if (table === "#recordsTable") { const data = await request(`/inventory/records/${item.inventory_record_id}`); return showDetails("庫存異動紀錄", data); }
    const purchase = state.orderType === "purchase", path = purchase ? "/purchase-orders" : "/sales-orders", id = purchase ? item.purchase_order_id : item.sales_order_id;
    const data = await request(`${path}/${id}`);
    showDetails(purchase ? "採購單明細" : "銷售單明細", data, async (status) => {
      if (status === "已取消") {
        const effect = purchase ? "已入庫的商品將從庫存扣回；若庫存不足，將無法取消。" : "已出庫的商品將補回庫存。";
        if (!await confirmOrderCancellation(`確定取消${purchase ? "採購單" : "銷售單"} #${id}？${effect}`)) return;
        await send(`${path}/${id}/cancel`, "PATCH");
      } else {
        await send(`${path}/${id}/status`, "PATCH", { status });
      }
      qs("#editorDialog").close(); showToast(status === "已取消" ? "訂單已取消" : "訂單狀態已更新");
      await Promise.all([purchase ? loadPurchaseOrders() : loadSalesOrders(), loadInventory(), loadRecords(), loadProducts()]);
    });
  } catch (error) { showToast(error.message); }
}

function showDetails(title, data, updateStatus) {
  dialog(title, [], null, (container) => {
    if (Array.isArray(data.items)) {
      const summary = document.createElement("p");
      const partner = data.supplier_name || data.customer_name || "";
      summary.textContent = `對象：${partner}　狀態：${data.status}　付款方式：${data.payment_method}　訂單總金額：${formatMoney(data.total_amount)}`;
      container.appendChild(summary);
      const wrap = document.createElement("div"); wrap.className = "table-wrap";
      const table = document.createElement("table"); table.className = "detail-table";
      const head = document.createElement("thead"), header = document.createElement("tr");
      ["商品編號", "商品名稱", "數量", "單價", "小計"].forEach((label) => { const th = document.createElement("th"); th.textContent = label; header.appendChild(th); });
      head.appendChild(header); table.appendChild(head);
      const body = document.createElement("tbody");
      data.items.forEach((item) => {
        const row = document.createElement("tr");
        [item.product_code, item.product_name, item.quantity, formatMoney(item.purchase_price ?? item.sales_price), formatMoney(item.subtotal)].forEach((value) => { const cell = document.createElement("td"); cell.textContent = value ?? ""; row.appendChild(cell); });
        body.appendChild(row);
      });
      if (!data.items.length) { const row = document.createElement("tr"), cell = document.createElement("td"); cell.colSpan = 5; cell.textContent = "此訂單沒有商品明細"; row.appendChild(cell); body.appendChild(row); }
      table.appendChild(body); wrap.appendChild(table); container.appendChild(wrap);
    } else if (data.inventory_record_id !== undefined) {
      const details = document.createElement("dl");
      details.className = "record-details";
      const fields = [
        ["紀錄編號", data.inventory_record_id],
        ["商品編號", data.product_code],
        ["商品名稱", data.product_name],
        ["異動時間", formatDate(data.record_time)],
        ["異動類型", data.change_type],
        ["異動數量", data.change_quantity],
        ["當次異動後庫存", data.stock_after ?? "未記錄"],
      ];
      fields.forEach(([label, value]) => {
        const term = document.createElement("dt"), description = document.createElement("dd");
        term.textContent = label;
        description.textContent = value ?? "";
        details.append(term, description);
      });
      container.appendChild(details);
    } else {
      const pre = document.createElement("pre"); pre.className = "details-output"; pre.textContent = JSON.stringify(data, null, 2); container.appendChild(pre);
    }
    if (updateStatus && data.status !== "已取消") {
      const select = document.createElement("select"); ["待處理", "已完成"].forEach((value) => select.add(new Option(value, value))); select.value = data.status;
      const button = document.createElement("button"); button.type = "button"; button.className = "primary-button"; button.textContent = "更新狀態";
      button.onclick = async () => { try { await updateStatus(select.value); } catch (error) { qs("#dialogError").textContent = error.message; } };
      const cancel = document.createElement("button"); cancel.type = "button"; cancel.className = "danger-button"; cancel.textContent = title === "採購單明細" ? "取消採購單" : "取消銷售單";
      cancel.onclick = async () => { cancel.disabled = true; try { await updateStatus("已取消"); } catch (error) { qs("#dialogError").textContent = error.message; } finally { cancel.disabled = false; } };
      container.append(select, button, cancel);
    }
  });
}

function renderReport(data) {
  const target = qs("#reportOutput"), rows = Array.isArray(data) ? data : [data]; target.replaceChildren();
  if (!rows.length) { target.textContent = "目前沒有資料"; return; }
  const table = document.createElement("table"), head = document.createElement("thead"), body = document.createElement("tbody"), header = document.createElement("tr");
  const labels = { product_id: "商品 ID", product_code: "商品編號", product_name: "商品名稱", category: "類別", sales_quantity: "銷售數量", sales_amount: "銷售金額", sales_month: "銷售月份", purchase_month: "採購月份", order_count: "訂單數", total_amount: "總金額", product_count: "商品種類", total_quantity: "庫存總數", total_value: "庫存總價值", quantity: "庫存數量" };
  const keys = Object.keys(rows[0]); keys.forEach((key) => { const th = document.createElement("th"); th.textContent = labels[key] || key; header.appendChild(th); }); head.appendChild(header);
  rows.forEach((item) => { const tr = document.createElement("tr"); keys.forEach((key) => { const td = document.createElement("td"); td.textContent = item[key] ?? ""; tr.appendChild(td); }); body.appendChild(tr); });
  table.append(head, body); target.appendChild(table);
}

function setupActions() {
  qs("#dialogClose").onclick = () => qs("#editorDialog").close();
  qs("#addProduct").onclick = () => productEditor();
  qs("#addCustomer").onclick = () => partnerEditor("customer");
  qs("#addSupplier").onclick = () => partnerEditor("supplier");
  qs("#orderListTab").onclick = () => showOrderPanel("list");
  qs("#orderCreateTab").onclick = () => { showOrderPanel("create"); loadOrderOptions(); };
  qs("#orderAddItem").onclick = addOrderItem;
  qs("#orderCreateForm").onsubmit = submitOrder;
  qs("#adjustInventory").onclick = async () => {
    let products;
    try { products = await request("/products"); }
    catch (error) { showToast(`無法載入商品：${error.message}`); return; }
    dialog("新增庫存異動", [
    { name: "product", label: "商品（搜尋名稱或編號）", required: true },
    { name: "change_type", label: "類型", options: ["調整", "入庫", "出庫"] },
    { name: "change_quantity", label: "異動數量（增加填正數，減少填負數）", type: "number", required: true },
  ], async (data) => {
    const product = products.find((item) => productOption(item) === data.get("product"));
    if (!product) throw new Error("請從下拉選單選擇商品");
    const quantity = Number(data.get("change_quantity")), type = data.get("change_type");
    if (!quantity || (type === "入庫" && quantity < 0) || (type === "出庫" && quantity > 0)) throw new Error("請確認異動數量：入庫為正數，出庫為負數，且不可為零");
    if (!confirm(`確定新增 ${quantity} 的庫存異動？`)) throw new Error("已取消操作");
    await send("/inventory/adjustments", "POST", { product_id: product.product_id, change_type: type, change_quantity: quantity });
    await Promise.all([loadInventory(), loadRecords(), loadProducts()]);
  }, (container) => {
    const input = container.querySelector('[name="product"]');
    input.setAttribute("list", "adjustProductOptions");
    input.setAttribute("autocomplete", "off");
    input.placeholder = "搜尋商品名稱或編號";
    const options = document.createElement("datalist");
    options.id = "adjustProductOptions";
    options.replaceChildren(...products.map((item) => new Option("", productOption(item))));
    container.appendChild(options);
  });
  };
}

async function init() {
  bindEvents();
  try {
    await request("/health");
    await Promise.all([loadProducts(), loadCustomers(), loadSuppliers(), loadInventory(), loadRecords()]);
  } catch (error) {
    setStatus("API 未連線", "error");
    showToast("請先啟動後端 API");
  }
}

init();
