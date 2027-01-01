// The page has three jobs:
// 1. Load all products once from /api/products and draw the calendar.
// 2. Filter the calendar by category and name. This needs no new request.
// 3. Load the price history of a product when the user opens it, and draw the chart.

const MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];

const find = (id) => document.getElementById(id);
const filters = find("filters");
const period = find("period");
const details = find("details");

let products = [];
let month = 0; // month of the newest prices, 0 is January
let weeks = []; // price history of the open product
let opened = null;

// Text
function money(value) {
  return value.toLocaleString("tr-TR", { minimumFractionDigits: value % 1 ? 2 : 0, maximumFractionDigits: 2 }) + " TL";
}

function dateText(day) {
  const [year, number, date] = day.split("-").map(Number);
  return `${date} ${MONTHS[number - 1]} ${year}`;
}

function element(tag, className = "", text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

// 0.62 becomes -38: this month is normally 38% cheaper than the average of the year.
function difference(index) {
  return Math.round(100 * (index - 1));
}

function signed(number) {
  return number > 0 ? `+${number}` : String(number).replace("-", "−");
}

function level(index) {
  const number = difference(index);
  if (number <= -25) return 1;
  if (number <= -10) return 2;
  if (number < 10) return 3;
  return number < 25 ? 4 : 5;
}

// 1. Calendar
async function start() {
  try {
    const response = await fetch("api/products");
    if (!response.ok) throw new Error(response.status);
    const answer = await response.json();
    products = answer.products;
    month = Number(answer.day.slice(5, 7)) - 1;
    find("day").textContent = `${dateText(answer.day)} fiyatları`;
  } catch (error) {
    find("status").textContent = "Fiyatlar yüklenemedi. Lütfen sayfayı yenileyin.";
    return;
  }
  products.sort((a, b) => a.name.localeCompare(b.name, "tr"));
  drawLists();
  drawCalendar();
}

function drawLists() {
  const onSale = products.filter((product) => product.on_sale);
  const cheap = onSale.filter((product) => product.months[month] !== null && product.months[month] < 0.9)
    .sort((a, b) => a.months[month] - b.months[month]).slice(0, 5);
  find("cheap").replaceChildren(...cheap.map((product) => listItem(product.name, money(product.price))));

  const change = (product) => 100 * (product.price / product.month_ago - 1);
  const rising = onSale.filter((product) => product.month_ago && change(product) > 0)
    .sort((a, b) => change(b) - change(a)).slice(0, 5);
  find("rising").replaceChildren(...rising.map((product) => listItem(product.name, `+%${Math.round(change(product))}`)));
}

function listItem(name, value) {
  const item = element("li", "", `${name} `);
  item.append(element("strong", "", value));
  return item;
}

function drawCalendar() {
  const head = element("tr");
  head.append(element("th", "name", "Ürün"), ...MONTHS.map((name, i) => {
    const cell = element("th", i === month ? "now" : "");
    cell.append(element("span", "", name.slice(0, 3)));
    return cell;
  }), element("th", "amount", "Güncel fiyat"));
  document.querySelector("#calendar thead").replaceChildren(head);

  // 2. Filter
  const category = filters.elements.category.value;
  const search = filters.elements.search.value.trim().toLocaleLowerCase("tr");
  const shown = products.filter((product) =>
    (!category || product.category === category) && product.name.toLocaleLowerCase("tr").includes(search));
  document.querySelector("#calendar tbody").replaceChildren(...shown.map(drawRow));
  find("status").textContent = shown.length ? `${shown.length} ürün` : "Bu aramaya uyan ürün yok.";
}

function drawRow(product) {
  const row = element("tr");
  const name = element("td", "name");
  const button = element("button", "", product.name);
  button.type = "button";
  // A click on the button also reaches the row, so the keyboard works too.
  row.addEventListener("click", () => openDetails(product));
  name.append(button);
  const cells = product.months.map((index, i) => {
    const cell = element("td", i === month ? "now" : "");
    const tile = element("span", "tile");
    if (index !== null) {
      tile.dataset.level = level(index);
      tile.textContent = signed(difference(index));
      tile.title = `${product.name}, ${MONTHS[i]}: yıl ortalamasına göre ${signed(difference(index))}%`;
    }
    cell.append(tile);
    return cell;
  });
  const amount = element("td", "amount");
  if (product.on_sale) amount.append(element("strong", "", money(product.price)), element("span", "", ` / ${product.unit}`));
  else amount.append(element("span", "", "Mevsimi değil"));
  row.append(name, ...cells, amount);
  return row;
}

// 3. Details
async function openDetails(product) {
  opened = product;
  find("category").textContent = product.category;
  find("name").textContent = product.name;
  find("price").textContent = `${money(product.price)} / ${product.unit}`;
  find("range").textContent = `En düşük ${money(product.low)}, en yüksek ${money(product.high)}`;
  const known = product.months.map((index, i) => ({ index, name: MONTHS[i] })).filter((item) => item.index !== null);
  const cheapest = known.sort((a, b) => a.index - b.index)[0];
  const season = `Genelde en ucuz olduğu ay: ${cheapest.name}.`;
  find("season").textContent = product.on_sale ? season : `Şu an mevsimi değil. Bu fiyat ${dateText(product.day)} tarihinden. ${season}`;

  const earlier = [["Bir hafta önce", product.week_ago], ["Dört hafta önce", product.month_ago], ["Bir yıl önce", product.year_ago]];
  find("earlier").replaceChildren(...earlier.map(([label, value]) => box(label, value === null ? "Satılmıyordu" : money(value))));

  find("outlook").hidden = !product.outlook;
  if (product.outlook) {
    find("expected").textContent = `${money(Math.round(product.outlook.expected))} civarı`;
    find("expected-range").textContent = `olası aralık ${Math.round(product.outlook.low)} - ${money(Math.round(product.outlook.high))}`;
  }

  weeks = [];
  drawChart();
  find("years").replaceChildren();
  if (!details.open) details.showModal();
  try {
    const response = await fetch(`api/products/${product.id}/history`);
    if (!response.ok) throw new Error(response.status);
    const answer = await response.json();
    if (product !== opened) return; // another product was opened while this one was loading
    weeks = answer.weeks;
    drawChart();
    find("years").replaceChildren(...answer.years.slice(-4).map(yearBox));
  } catch (error) {
    if (product === opened) find("point").textContent = "Fiyat geçmişi yüklenemedi.";
  }
}

function box(label, value) {
  const node = element("div");
  node.append(element("dt", "", label), element("dd", "", value));
  return node;
}

function yearBox(year) {
  const node = box(year.year, money(year.price));
  const change = year.change_percent;
  if (change !== null) {
    node.lastChild.append(element("span", "", `%${Math.abs(change).toLocaleString("tr-TR")} ${change < 0 ? "düşüş" : "artış"}`));
  }
  return node;
}

// Chart
const BOX = { left: 46, right: 690, top: 12, bottom: 222 };
let scales = null;

function svg(tag, attributes, text = "") {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  node.textContent = text;
  return node;
}

function niceStep(highest) {
  const rough = highest / 4;
  const power = 10 ** Math.floor(Math.log10(rough));
  return [1, 2, 2.5, 5, 10].map((n) => n * power).find((step) => step >= rough);
}

function drawChart() {
  const chart = find("chart");
  chart.replaceChildren();
  find("point").textContent = "";
  scales = null;
  if (weeks.length === 0) return;

  // The period is counted back from the newest week, and weeks without a price stay as a gap.
  const time = (day) => Date.parse(day);
  const last = time(weeks.at(-1).week);
  const first = last - Number(period.elements.weeks.value) * 7 * 86400000;
  const shown = weeks.filter((week) => time(week.week) >= first);
  const start = time(shown[0].week);
  const step = niceStep(Math.max(...shown.map((week) => week.price)));
  const highest = step * Math.ceil(Math.max(...shown.map((week) => week.price)) / step);
  const x = (day) => BOX.left + (BOX.right - BOX.left) * (time(day) - start) / Math.max(1, last - start);
  const y = (price) => BOX.bottom - (BOX.bottom - BOX.top) * price / highest;
  scales = { shown, x, y };

  for (let value = 0; value <= highest + step / 2; value += step) {
    chart.append(
      svg("line", { class: "grid", x1: BOX.left, x2: BOX.right, y1: y(value), y2: y(value) }),
      svg("text", { x: BOX.left - 6, y: y(value) + 4, "text-anchor": "end" }, value.toLocaleString("tr-TR")),
    );
  }
  let path = "";
  shown.forEach((week, i) => {
    const gap = i === 0 || time(week.week) - time(shown[i - 1].week) > 21 * 86400000;
    path += `${gap ? "M" : "L"}${x(week.week).toFixed(1)} ${y(week.price).toFixed(1)}`;
  });
  chart.append(svg("path", { class: "price-line", d: path }));
  for (const share of [0, 0.25, 0.5, 0.75, 1]) {
    const day = new Date(start + share * (last - start)).toISOString().slice(0, 10);
    const [year, number] = day.split("-");
    chart.append(svg("text", {
      class: share === 0.25 || share === 0.75 ? "between" : "",
      x: x(day), y: 244, "text-anchor": share === 0 ? "start" : share === 1 ? "end" : "middle",
    }, `${MONTHS[number - 1].slice(0, 3)} ${year}`));
  }
  chart.append(svg("circle", { id: "marker", r: 4, visibility: "hidden" }));
}

// Show the price of the week under the pointer.
function showPoint(event) {
  if (!scales) return;
  const chart = find("chart");
  const box = chart.getBoundingClientRect();
  const position = (event.clientX - box.left) * 700 / box.width;
  const distance = (week) => Math.abs(scales.x(week.week) - position);
  const nearest = scales.shown.reduce((best, week) => (distance(week) < distance(best) ? week : best));
  const marker = find("marker");
  marker.setAttribute("cx", scales.x(nearest.week));
  marker.setAttribute("cy", scales.y(nearest.price));
  marker.setAttribute("visibility", "visible");
  find("point").textContent = `${dateText(nearest.week)} haftası: ${money(nearest.price)}`;
}

// Events
filters.addEventListener("input", drawCalendar);
filters.addEventListener("submit", (event) => event.preventDefault());
period.addEventListener("input", drawChart);
find("chart").addEventListener("pointermove", showPoint);
find("chart").addEventListener("pointerdown", showPoint);
find("close").addEventListener("click", () => details.close());

const modeButton = find("mode");
function setMode(dark) {
  document.documentElement.classList.toggle("dark", dark);
  modeButton.textContent = dark ? "Açık mod" : "Karanlık mod";
}
modeButton.addEventListener("click", () => setMode(!document.documentElement.classList.contains("dark")));
setMode(window.matchMedia("(prefers-color-scheme: dark)").matches);

start();
