const API_BASE = "http://127.0.0.1:8000";

const viewTitles = {
  products: "商品管理",
  partners: "客戶與供應商",
  inventory: "庫存查詢",
  orders: "訂單查詢",
  reports: "報表中心",
};

const state = {
  activeView: "products",
};

function qs(selector) {
  return document.querySelector(selector);
}

function qsa(selector) {
  return [...document.querySelectorAll(selector)];
}

function showToast(message) {
  const toast = qs("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  window.setTimeout(() => toast.classList.remove("show"), 2600);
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

async function request(path, params = {}) {
  const response = await fetch(buildUrl(path, params));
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
  tbody.innerHTML = "";

  if (!rows.length) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = columns.length;
    cell.textContent = "目前沒有資料";
    row.appendChild(cell);
    tbody.appendChild(row);
    return;
  }

  rows.forEach((item) => {
    const row = document.createElement("tr");
    columns.forEach((column) => {
      const cell = document.createElement("td");
      const value = typeof column.value === "function" ? column.value(item) : item[column.value];
      cell.textContent = value ?? "";
      if (column.numeric) cell.classList.add("numeric");
      row.appendChild(cell);
    });
    tbody.appendChild(row);
  });
}

async function loadProducts() {
  try {
    const products = await request("/products", {
      keyword: qs("#productKeyword").value.trim(),
      category: qs("#productCategory").value,
    });
    renderRows("#productsTable", products, [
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
    const records = await request("/inventory/records", {
      product_id: qs("#recordProductId").value,
      change_type: qs("#recordChangeType").value,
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

async function loadPurchaseOrders() {
  try {
    const orders = await request("/purchase-orders");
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
    const orders = await request("/sales-orders");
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
    const data = await request(`/reports/${reportName}`);
    qs("#reportOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) {
    setStatus("API 錯誤", "error");
    showToast(error.message);
  }
}

function switchView(viewName) {
  state.activeView = viewName;
  qsa(".nav-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === viewName);
  });
  qsa(".view").forEach((view) => {
    view.classList.toggle("active", view.id === `${viewName}View`);
  });
  qs("#viewTitle").textContent = viewTitles[viewName];
}

function bindEvents() {
  qsa(".nav-button").forEach((button) => {
    button.addEventListener("click", () => switchView(button.dataset.view));
  });

  qs("#loadProducts").addEventListener("click", loadProducts);
  qs("#loadCustomers").addEventListener("click", loadCustomers);
  qs("#loadSuppliers").addEventListener("click", loadSuppliers);
  qs("#loadInventory").addEventListener("click", loadInventory);
  qs("#loadLowStock").addEventListener("click", loadLowStock);
  qs("#loadRecords").addEventListener("click", loadRecords);
  qs("#loadPurchaseOrders").addEventListener("click", loadPurchaseOrders);
  qs("#loadSalesOrders").addEventListener("click", loadSalesOrders);

  qsa("[data-report]").forEach((button) => {
    button.addEventListener("click", () => loadReport(button.dataset.report));
  });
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
