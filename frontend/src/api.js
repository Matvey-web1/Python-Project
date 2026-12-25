export async function api(url, method = "GET", data) {
  const token = sessionStorage.getItem("access");
  const headers = token ? { Authorization: "Bearer " + token } : {};
  const form = data instanceof URLSearchParams;
  if (data && !form) headers["Content-Type"] = "application/json";
  const response = await fetch(url, {
    method,
    headers,
    body: form ? data : JSON.stringify(data),
  });
  if (response.status === 204) return;
  const body = await response.json();
  if (!response.ok) {
    if (response.status === 401 && token && url != "/auth/login") {
      sessionStorage.removeItem("access");
      window.dispatchEvent(new Event("expired"));
    }
    throw new Error(
      typeof body.detail === "string"
        ? body.detail
        : "Проверьте заполненные поля",
    );
  }
  return body;
}

export const price = (n) => n.toLocaleString("ru-RU") + " ₽";
export const picture = (p) => "/images/" + p.image + ".webp";
export const categories = ["Все", "Одежда", "Головные уборы", "Очки"];
export const statuses = {
  new: "Принят",
  ready: "Готов к выдаче",
  completed: "Выдан",
  cancelled: "Отменён",
};
export const freshId = () =>
  "10000000-1000-4000-8000-100000000000".replace(/[018]/g, (c) =>
    (
      c ^
      (crypto.getRandomValues(new Uint8Array(1))[0] & (15 >> (c / 4)))
    ).toString(16),
  );
