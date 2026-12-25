import React, { useEffect, useState } from "react";
import { api, price, picture, categories, statuses } from "./api";
import { ArrowUpRight, Pencil, Plus } from "lucide-react";

export function Auth({ onLogin, checkout }) {
  const [signup, set] = useState(false),
    [error, fail] = useState(""),
    [busy, wait] = useState(false);
  async function submit(e) {
    e.preventDefault();
    const { email, password } = Object.fromEntries(new FormData(e.target));
    wait(true);
    fail("");
    try {
      if (signup) await api("/auth/register", "POST", { email, password });
      const data = await api(
        "/auth/login",
        "POST",
        new URLSearchParams({ username: email, password }),
      );
      sessionStorage.setItem("access", data.access_token);
      onLogin(await api("/auth/me"));
    } catch (err) {
      fail(err.message);
    } finally {
      wait(false);
    }
  }
  return (
    <form onSubmit={submit} className="stack">
      <h3>{signup ? "Создать аккаунт" : "Войти в аккаунт"}</h3>
      {checkout && (
        <p>Для оформления войдите в аккаунт. Товары останутся в корзине.</p>
      )}
      <label>
        Электронная почта
        <input
          type="email"
          placeholder="name@example.com"
          autoComplete="email"
          name="email"
          required
        />
      </label>
      <label>
        Пароль
        <input
          name="password"
          type="password"
          minLength={8}
          maxLength={128}
          autoComplete={signup ? "new-password" : "current-password"}
          placeholder="От 8 символов"
          required
        />
      </label>
      {error && <p className="error">{error}</p>}
      <button className="solid" disabled={busy}>
        {signup ? "Зарегистрироваться" : "Войти"} <ArrowUpRight />
      </button>
      <button
        type="button"
        className="textlink"
        onClick={() => {
          set(!signup);
          fail("");
        }}
      >
        {signup
          ? "Уже есть аккаунт? Войти"
          : "Нет аккаунта? Зарегистрироваться"}
      </button>
    </form>
  );
}

function Edit({ initial, close, save }) {
  const [p, set] = useState(
    initial || {
      name: "",
      price: 3000,
      image: "p0",
      category: categories[2],
      sizes: { "ONE SIZE": 1 },
      active: true,
      color: "",
      description: "",
    },
  );
  const [error, fail] = useState("");
  const field = (k) => ({
    value: p[k],
    onChange: (e) => set({ ...p, [k]: e.target.value }),
    required: true,
  });
  async function submit(e) {
    e.preventDefault();
    const { id, ...payload } = p;
    try {
      await api("/products" + (id ? "/" + id : ""), id ? "PUT" : "POST", {
        ...payload,
        price: Number(p.price),
      });
      save();
    } catch (err) {
      fail(err.message);
    }
  }
  return (
    <form className="stack" onSubmit={submit}>
      <button className="textlink" type="button" onClick={close}>
        ← К товарам
      </button>
      <label>
        Название
        <input {...field("name")} maxLength={80} />
      </label>
      <label>
        Категория
        <select {...field("category")}>
          {categories.slice(1).map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>
      </label>
      <label>
        Описание
        <textarea {...field("description")} maxLength={600} />
      </label>
      <label>
        Цвет
        <input {...field("color")} />
      </label>
      <label>
        Цена в рублях
        <input {...field("price")} type="number" min={1} max={1000000} />
      </label>
      <div className="thumbnails">
        {Array.from({ length: 9 }, (_, i) => (
          <button
            type="button"
            key={i}
            className={p.image === "p" + i ? "chosen" : ""}
            onClick={() => set({ ...p, image: "p" + i })}
          >
            <img alt={"Фото " + (i + 1)} src={"/images/p" + i + ".webp"} />
          </button>
        ))}
      </div>
      <span>Остатки по размерам</span>
      <div className="line">
        {["ONE SIZE", "XS", "S", "M", "L", "XL"].map((s) => (
          <label key={s}>
            {s}
            <input
              type="number"
              min={0}
              max={10000}
              value={p.sizes[s] ?? ""}
              onChange={(e) => {
                const sizes = { ...p.sizes };
                if (e.target.value === "") delete sizes[s];
                else sizes[s] = Number(e.target.value);
                set({ ...p, sizes });
              }}
            />
          </label>
        ))}
      </div>
      <label>
        <input
          type="checkbox"
          checked={p.active}
          onChange={() => set({ ...p, active: !p.active })}
        />{" "}
        Показывать в каталоге
      </label>
      {error && <p className="error">{error}</p>}
      <button className="solid">Сохранить</button>
    </form>
  );
}

export function Account({ user, logout, refresh, goShop }) {
  const [tab, set] = useState("mine"),
    [orders, load] = useState([]),
    [goods, fill] = useState([]),
    [edit, editing] = useState(null),
    [error, fail] = useState("");
  const admin = user.role === "admin";
  useEffect(() => {
    let live = true,
      t;
    async function fetchTab() {
      try {
        if (tab === "catalog") {
          const rows = await api("/products/manage");
          if (live) fill(rows);
        } else {
          const rows = await api(tab === "mine" ? "/orders" : "/orders/manage");
          if (live) {
            load(rows);
            if (rows.some((o) => !o.confirmation))
              t = setTimeout(fetchTab, 2000);
          }
        }
      } catch (err) {
        if (live) fail(err.message);
      }
    }
    fetchTab();
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [tab, edit]);
  async function change(id, status) {
    try {
      const data = await api("/orders/" + id, "PATCH", { status });
      load(orders.map((o) => (o.id === id ? data : o)));
      refresh();
    } catch (err) {
      fail(err.message);
    }
  }
  if (edit)
    return (
      <Edit
        initial={edit.id ? edit : null}
        close={() => editing(null)}
        save={() => {
          editing(null);
          refresh();
        }}
      />
    );
  return (
    <div className="stack">
      <div className="line">
        <strong>{user.email}</strong>
        <button className="textlink" onClick={logout}>
          Выйти
        </button>
      </div>
      {admin ? (
        <div className="tabs">
          {[
            ["mine", "Мои заказы"],
            ["all", "Все заказы"],
            ["catalog", "Товары"],
          ].map(([key, title]) => (
            <button
              key={key}
              className={tab === key ? "on" : ""}
              onClick={() => {
                load([]);
                set(key);
                fail("");
              }}
            >
              {title}
            </button>
          ))}
        </div>
      ) : (
        <h3>Мои заказы</h3>
      )}
      {error && <p className="error">{error}</p>}
      {tab === "catalog" ? (
        <>
          <button className="solid" onClick={() => editing({})}>
            Добавить товар <Plus />
          </button>
          {goods.map((p) => (
            <button className="mini" key={p.id} onClick={() => editing(p)}>
              <img src={picture(p)} />
              <span>
                {p.name} · {price(p.price)}
                <small>{p.active ? "В каталоге" : "Скрыт"}</small>
              </span>
              <Pencil size={17} />
            </button>
          ))}
        </>
      ) : orders.length ? (
        orders.map((o) => (
          <div key={o.id} className="order stack">
            <div className="line">
              <b>
                № {o.id} · {new Date(o.created_at).toLocaleDateString("ru-RU")}
              </b>
              <em>{statuses[o.status]}</em>
            </div>
            {tab === "all" && <small>Покупатель № {o.user_id}</small>}
            {o.items.map((i) => (
              <div className="mini" key={i.product_id + i.size}>
                <img src={picture(i)} />
                <span>
                  {i.name}
                  <small>
                    {i.size} × {i.quantity}
                  </small>
                </span>
                {price(i.price * i.quantity)}
              </div>
            ))}
            <b>Итого {price(o.total)}</b>
            {o.status === "new" && (
              <p>{o.confirmation || "Готовим подтверждение…"}</p>
            )}
            {tab === "all" && ["new", "ready"].includes(o.status) && (
              <div className="line">
                <button
                  className="outline"
                  onClick={() =>
                    change(o.id, o.status === "new" ? "ready" : "completed")
                  }
                >
                  {o.status === "new" ? "Готов к выдаче" : "Выдать"}
                </button>
                <button
                  className="textlink"
                  onClick={() => change(o.id, "cancelled")}
                >
                  Отменить заказ
                </button>
              </div>
            )}
          </div>
        ))
      ) : (
        <>
          <p>Здесь появятся заказы.</p>
          <button className="solid" onClick={goShop}>
            В каталог <ArrowUpRight />
          </button>
        </>
      )}
    </div>
  );
}
