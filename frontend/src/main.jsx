import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowRight,
  ArrowLeft,
  ArrowUpRight,
  ArrowUp,
  Heart,
  UserRound,
  Search,
  ShoppingBag,
  X,
  Plus,
  Minus,
  Menu,
  SlidersHorizontal,
  ChevronDown,
} from "lucide-react";
import "@fontsource-variable/manrope";
import "@fontsource-variable/archivo";
import "@fontsource-variable/roboto-condensed";
import { api, picture, price, categories, freshId } from "./api";
import { Account, Auth } from "./Account";
import "./styles.css";

function useSaved(key, def) {
  const [v, set] = useState(
    () => JSON.parse(localStorage.getItem(key) || "null") ?? def,
  );
  useEffect(() => localStorage.setItem(key, JSON.stringify(v)), [v, key]);
  return [v, set];
}
function Logo() {
  return (
    <button
      className="logo"
      onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
    >
      <svg viewBox="0 0 30 30" aria-hidden="true">
        <path
          fill="currentColor"
          d="M12 0l6 10 12-2-9 9 5 11-11-6-10 8 3-13-8-7 12 1z"
        />
      </svg>
      BESSPREDEL
    </button>
  );
}
function Hero({ shop }) {
  const [slide, show] = useState(0);
  const [label, title, action, cat] = [
    ["Коллекция  /  FW 26", "DROP 01", "Смотреть коллекцию", "Все"],
    [
      "Аксессуары  /  FW 26",
      "HEADWEAR",
      "Выбрать головной убор",
      "Головные уборы",
    ],
    ["Одежда  /  FW 26", "BASICS", "Смотреть одежду", "Одежда"],
  ][slide];
  return (
    <section className={"hero slide" + slide}>
      <div key={slide} className="shots">
        {(slide === 0
          ? ["tee", "cap"]
          : slide === 1
            ? ["cap", "box"]
            : ["store", "tee"]
        ).map((n) => (
          <img
            key={n}
            src={"/images/" + n + ".webp"}
            alt="Кампания BESSPREDEL"
          />
        ))}
      </div>
      <div className="campaign">
        <div className="kicker">
          <i />
          {label}
        </div>
        <h1>{title}</h1>
        <button onClick={() => shop(cat)}>
          {action} <ArrowUpRight size={19} />
        </button>
      </div>
      <div className="switch">
        <span>0{slide + 1}</span>
        <b>
          <i style={{ left: slide * 33.333 + "%" }} />
        </b>
        <span>03</span>
        <button aria-label="Назад" onClick={() => show((slide + 2) % 3)}>
          <ArrowLeft />
        </button>
        <button aria-label="Далее" onClick={() => show((slide + 1) % 3)}>
          <ArrowRight />
        </button>
      </div>
    </section>
  );
}

function App() {
  const [products, load] = useState([]),
    [user, identify] = useState(null),
    [panel, setPanel] = useState(""),
    [current, pick] = useState(null);
  const [favorites, fav] = useSaved("favorites", []),
    [bag, save] = useSaved("bag", []),
    [key, rekey] = useSaved("checkoutKey", freshId());
  const [cat, filter] = useState("Все"),
    [sort, order] = useState("default"),
    [size, choose] = useState(""),
    [search, query] = useState("");
  const [error, fail] = useState(""),
    [broken, setBroken] = useState(false),
    [busy, wait] = useState(false),
    [returnTo, back] = useState(false);
  const refresh = () =>
    api("/products")
      .then((data) => {
        load(data);
        setBroken(false);
      })
      .catch(() => setBroken(true));
  function open(p) {
    setPanel(p);
    fail("");
    if (p !== "auth") back(false);
  }
  function shop(c = "Все") {
    open("");
    filter(c);
    document.getElementById("catalog").scrollIntoView({ behavior: "smooth" });
  }
  function detail(p) {
    pick(p.id);
    choose(Object.keys(p.sizes).length === 1 ? Object.keys(p.sizes)[0] : "");
    open("detail");
  }
  const product = products.find((p) => p.id === current);
  useEffect(() => {
    refresh();
    const expire = () => {
      identify(null);
      open("auth");
    };
    window.addEventListener("expired", expire);
    if (sessionStorage.getItem("access"))
      api("/auth/me")
        .then(identify)
        .catch(() => identify(null));
    return () => window.removeEventListener("expired", expire);
  }, []);
  useEffect(() => {
    document.body.style.overflow = panel ? "hidden" : "";
    const esc = (e) => {
      if (e.key === "Escape") open("");
    };
    document.addEventListener("keydown", esc);
    if (panel) document.querySelector("aside").scrollTop = 0;
    return () => document.removeEventListener("keydown", esc);
  }, [panel]);
  function toggle(p) {
    fav(
      favorites.includes(p.id)
        ? favorites.filter((id) => id !== p.id)
        : [...favorites, p.id],
    );
  }
  function heart(p) {
    return (
      <button
        className="heart"
        aria-label="Избранное"
        aria-pressed={favorites.includes(p.id)}
        onClick={() => toggle(p)}
      >
        <Heart fill={favorites.includes(p.id) ? "currentColor" : "none"} />
      </button>
    );
  }
  const visible = products.filter((p) => cat === "Все" || p.category === cat);
  if (sort !== "default")
    visible.sort((a, b) =>
      sort === "asc" ? a.price - b.price : b.price - a.price,
    );
  const matches = products.filter((p) =>
    panel === "favs"
      ? favorites.includes(p.id)
      : [p.name, p.color, p.category]
          .join(" ")
          .toLowerCase()
          .includes(search.trim().toLowerCase()),
  );
  const rows = bag.map((i) => ({
    ...i,
    p: products.find((p) => p.id === i.product_id),
  }));
  const count = bag.reduce((sum, i) => sum + i.quantity, 0),
    total = rows.reduce((sum, i) => sum + (i.p?.price || 0) * i.quantity, 0);
  function change(lines) {
    save(lines);
    rekey(freshId());
    fail("");
  }
  function add() {
    const at = bag.findIndex(
      (i) => i.product_id === product.id && i.size === size,
    );
    if (!size) return fail("Выберите размер");
    if ((bag[at]?.quantity || 0) >= Math.min(20, product.sizes[size]))
      return fail("Больше нет в наличии");
    change(
      at === -1
        ? [...bag, { product_id: product.id, size, quantity: 1 }]
        : bag.map((i, n) =>
            n === at ? { ...i, quantity: i.quantity + 1 } : i,
          ),
    );
    open("bag");
  }
  async function checkout() {
    if (!user) {
      back(true);
      open("auth");
      return;
    }
    wait(true);
    try {
      await api("/orders", "POST", { request_id: key, items: bag });
      change([]);
      open("account");
    } catch (err) {
      fail(err.message);
    } finally {
      wait(false);
      refresh();
    }
  }
  const titles = {
    bag: "Корзина (" + count + ")",
    search: "Поиск",
    favs: "Избранное",
    auth: "Аккаунт",
    account: "Личный кабинет",
    menu: "Меню",
    detail: "О товаре",
    about: "О бренде",
    delivery: "Получение заказа",
  };
  const toAccount = () => open(user ? "account" : "auth");
  return (
    <>
      <header>
        <button className="hamb" aria-label="Меню" onClick={() => open("menu")}>
          <Menu />
        </button>
        <nav>
          <button onClick={() => shop()}>Каталог</button>
          <button onClick={() => shop("Головные уборы")}>Головные уборы</button>
          <button onClick={() => open("about")}>О бренде</button>
        </nav>
        <Logo />
        <div className="tools">
          <button
            aria-label="Поиск"
            onClick={() => {
              query("");
              open("search");
            }}
          >
            <Search />
          </button>
          <button className="profile" aria-label="Профиль" onClick={toAccount}>
            <UserRound />
            {user && <i />}
          </button>
          <button aria-label="Избранное" onClick={() => open("favs")}>
            <Heart />
            {favorites.length > 0 && <i />}
          </button>
          <button aria-label="Корзина" onClick={() => open("bag")}>
            <ShoppingBag />
            <span>{count}</span>
          </button>
        </div>
      </header>
      <Hero shop={shop} />
      <main id="catalog">
        <div className="catalogtop">
          <h2>
            Каталог<sup>({String(visible.length).padStart(2, "0")})</sup>
          </h2>
          <div className="tabs">
            {categories.map((c) => (
              <button
                key={c}
                className={cat === c ? "on" : ""}
                onClick={() => filter(c)}
              >
                {c}
              </button>
            ))}
          </div>
          <label className="sort">
            <SlidersHorizontal size={17} />
            {sort === "asc"
              ? "Сначала дешевле"
              : sort === "desc"
                ? "Сначала дороже"
                : "Сортировка"}{" "}
            <ChevronDown size={15} />
            <select
              aria-label="Сортировка"
              value={sort}
              onChange={(e) => order(e.target.value)}
            >
              <option value="default">По умолчанию</option>
              <option value="asc">Сначала дешевле</option>
              <option value="desc">Сначала дороже</option>
            </select>
          </label>
        </div>
        {broken ? (
          <button className="outline" onClick={refresh}>
            Не удалось загрузить каталог. Повторить
          </button>
        ) : (
          !visible.length && <p>Пока нет товаров</p>
        )}
        <div className="grid">
          {visible.map((p) => (
            <article key={p.id}>
              <button className="card" onClick={() => detail(p)}>
                <div className="picture">
                  <img src={picture(p)} alt={p.name} />
                  <span className="quick">
                    <Plus />
                  </span>
                </div>
                <div className="line">
                  <strong>{p.name}</strong>
                  <span>{price(p.price)}</span>
                </div>
                <small>
                  {Object.values(p.sizes).some(Boolean)
                    ? p.color
                    : "Распродано"}
                </small>
              </button>
              {heart(p)}
            </article>
          ))}
        </div>
      </main>
      <section className="brand">
        <img src="/images/store.webp" alt="Витрина BESSPREDEL" />
        <div>
          <h2>Свои правила</h2>
          <p>
            Одна кепка, три разных образа. Так начиналась коллекция для нашей
            команды. Когда покупатели стали спрашивать, где взять такую же, мы
            открыли дроп для всех.
          </p>
          <button className="outline" onClick={() => open("about")}>
            О бренде <ArrowUpRight />
          </button>
        </div>
      </section>
      <footer>
        <Logo />
        <button onClick={() => open("delivery")}>Получение заказа</button>
        <span>Учебная витрина · без оплаты</span>
        <button
          aria-label="Наверх"
          onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
        >
          <ArrowUp />
        </button>
      </footer>
      {panel && (
        <div
          className="layer"
          onMouseDown={(e) => {
            if (e.target === e.currentTarget && !busy) open("");
          }}
        >
          <aside role="dialog" aria-modal="true" aria-label={titles[panel]}>
            <div className="drawerhead">
              <h2>{titles[panel]}</h2>
              <button aria-label="Закрыть" onClick={() => open("")}>
                <X />
              </button>
            </div>
            <div className="stack content">
              {panel === "menu" && (
                <>
                  {categories.map((c) => (
                    <button
                      className="line menuitem"
                      key={c}
                      onClick={() => shop(c)}
                    >
                      {c === "Все" ? "Каталог" : c}
                      <ArrowUpRight />
                    </button>
                  ))}
                  <button className="menuitem" onClick={toAccount}>
                    Личный кабинет
                  </button>
                  <button className="menuitem" onClick={() => open("about")}>
                    О бренде
                  </button>
                </>
              )}
              {panel === "about" && (
                <>
                  <img src="/images/box.webp" />
                  <h3>BESSPREDEL</h3>
                  <p>Вещи — с характером. Образы — без правил.</p>
                  <p>
                    Мы хотели, чтобы в магазине было легко узнать своих, а
                    каждый в команде сохранил свой стиль. Так появились кепки,
                    панамы и шапки. Для первой партии мы отобрали пять моделей
                    из тридцати вариантов.
                  </p>
                  <button
                    className="solid"
                    onClick={() => shop("Головные уборы")}
                  >
                    К головным уборам <ArrowUpRight />
                  </button>
                </>
              )}
              {panel === "delivery" && (
                <>
                  <h3>Самовывоз</h3>
                  <p>
                    Это учебный магазин. Заказ резервирует товары в
                    демонстрационной базе. Деньги не списываются, выдача и
                    доставка не выполняются.
                  </p>
                  <p>
                    Текущий статус и подтверждение появятся в личном кабинете.
                  </p>
                  <button className="solid" onClick={toAccount}>
                    Личный кабинет
                  </button>
                </>
              )}
              {["search", "favs"].includes(panel) && (
                <>
                  {panel === "search" && (
                    <input
                      autoFocus
                      placeholder="Название, категория или цвет"
                      value={search}
                      onChange={(e) => query(e.target.value)}
                    />
                  )}
                  {matches.map((p) => (
                    <div key={p.id} className="line">
                      <button className="mini" onClick={() => detail(p)}>
                        <img src={picture(p)} />
                        <span>
                          {p.name}
                          <small>{price(p.price)}</small>
                        </span>
                      </button>
                      {heart(p)}
                    </div>
                  ))}
                  {!matches.length && (
                    <>
                      <p>
                        {panel === "favs"
                          ? "Нажмите на сердце рядом с товаром, чтобы сохранить его здесь."
                          : "Ничего не найдено"}
                      </p>
                      <button className="solid" onClick={() => shop()}>
                        В каталог
                      </button>
                    </>
                  )}
                </>
              )}
              {panel === "detail" && product && (
                <>
                  <div className="picture">
                    <img src={picture(product)} alt={product.name} />
                    {heart(product)}
                  </div>
                  <div className="line">
                    <h3>{product.name}</h3>
                    <strong>{price(product.price)}</strong>
                  </div>
                  <p>{product.description}</p>
                  <strong>Цвет · {product.color}</strong>
                  <div className="tabs">
                    {Object.entries(product.sizes)
                      .sort(
                        ([a], [b]) =>
                          ["ONE SIZE", "XS", "S", "M", "L", "XL"].indexOf(a) -
                          ["ONE SIZE", "XS", "S", "M", "L", "XL"].indexOf(b),
                      )
                      .map(([s, n]) => (
                        <button
                          key={s}
                          disabled={!n}
                          className={size === s ? "on" : ""}
                          onClick={() => {
                            choose(s);
                            fail("");
                          }}
                        >
                          {s}
                        </button>
                      ))}
                  </div>
                  <button
                    className="solid"
                    disabled={!Object.values(product.sizes).some(Boolean)}
                    onClick={add}
                  >
                    В корзину <Plus />
                  </button>
                </>
              )}
              {panel === "bag" &&
                (count ? (
                  <>
                    {rows.map(({ p, size, quantity, product_id }, idx) => {
                      const set = (q) =>
                        change(
                          bag
                            .map((i, n) =>
                              n === idx ? { ...i, quantity: q } : i,
                            )
                            .filter((i) => i.quantity > 0),
                        );
                      return (
                        <div key={product_id + size} className="mini bagrow">
                          {p && <img src={picture(p)} />}
                          <span>
                            {p?.name || "Товар недоступен"}
                            <small>
                              {size} ·{" "}
                              {quantity > (p?.sizes[size] || 0)
                                ? "Не хватает в наличии"
                                : price(p.price * quantity)}
                            </small>
                            <span className="quantity">
                              <button
                                aria-label="Минус"
                                onClick={() => set(quantity - 1)}
                              >
                                <Minus size={15} />
                              </button>
                              {quantity}
                              <button
                                aria-label="Плюс"
                                disabled={
                                  !p ||
                                  quantity >= Math.min(20, p.sizes[size] || 0)
                                }
                                onClick={() => set(quantity + 1)}
                              >
                                <Plus size={15} />
                              </button>
                            </span>
                          </span>
                          <button aria-label="Удалить" onClick={() => set(0)}>
                            <X size={18} />
                          </button>
                        </div>
                      );
                    })}
                    <div className="line">
                      <h3>Итого</h3>
                      <h3>{price(total)}</h3>
                    </div>
                    <p>
                      Самовывоз · Учебный заказ без оплаты и фактической выдачи.
                    </p>
                    <button
                      className="solid"
                      onClick={checkout}
                      disabled={
                        busy ||
                        rows.some((i) => i.quantity > (i.p?.sizes[i.size] || 0))
                      }
                    >
                      {busy ? "Оформляем…" : "Оформить заказ"} <ArrowRight />
                    </button>
                  </>
                ) : (
                  <>
                    <p>В корзине пока пусто</p>
                    <button className="solid" onClick={() => shop()}>
                      В каталог <ArrowUpRight />
                    </button>
                  </>
                ))}
              {panel === "auth" && (
                <Auth
                  checkout={returnTo}
                  onLogin={(u) => {
                    identify(u);
                    open(returnTo ? "bag" : "account");
                  }}
                />
              )}
              {panel === "account" && user && (
                <Account
                  user={user}
                  goShop={() => shop()}
                  refresh={refresh}
                  logout={() => {
                    sessionStorage.removeItem("access");
                    identify(null);
                    open("");
                  }}
                />
              )}
              {error && <p className="error">{error}</p>}
            </div>
          </aside>
        </div>
      )}
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
