const detailMessages = new Map([
  ["Current password is incorrect", "گذرواژهٔ فعلی درست نیست."],
  ["Could not validate credentials", "نشست شما معتبر نیست. دوباره وارد شوید."],
  ["Book not found", "کتاب پیدا نشد. فهرست را تازه‌سازی کنید."],
  ["Author profile already exists", "نمایهٔ نویسنده از قبل ساخته شده است."],
  ["Author profile not found", "نمایهٔ نویسنده پیدا نشد. ابتدا نمایه بسازید."],
  ["Book is not available", "این کتاب در حال حاضر در دسترس نیست."],
  ["You have not borrowed this book", "این کتاب در فهرست امانت‌های شما نیست."],
  ["Email already registered", "این ایمیل قبلاً ثبت شده است. وارد شوید یا ایمیل دیگری بنویسید."],
  ["Invalid credentials", "ایمیل یا گذرواژه درست نیست. اطلاعات را بررسی کنید."],
  ["Role must be user or author", "نقش باید کاربر یا نویسنده باشد."],
  ["Only authors can perform this action", "برای این کار باید نقش نویسنده داشته باشید."],
  ["Only authors are allowed", "این بخش فقط برای حساب نویسنده در دسترس است."],
  ["Only author can perform this action", "برای این کار باید نقش نویسنده داشته باشید."],
  ["Only admins can perform this action", "این بخش فقط برای مدیر کتابخانه است."],
  ["Only authors can see this", "این بخش فقط برای نویسنده‌هاست."],
  ["Admin must provide an author_id", "مدیر باید یک نویسنده برای این کتاب انتخاب کند."],
  ["Author not found", "نویسنده پیدا نشد. فهرست نویسندگان را تازه‌سازی کنید."],
  ["This book has borrow history and cannot be deleted", "این کتاب سابقهٔ امانت دارد و حذف نمی‌شود."],
  ["You are not the owner of this book", "فقط نویسندهٔ این کتاب می‌تواند آن را تغییر دهد."],
  ["Create an author profile before creating books", "پیش از ساخت کتاب، نمایهٔ نویسنده‌تان را بسازید."],
  ["Authors can only assign books to their own profile", "نویسنده فقط می‌تواند کتاب را به نمایهٔ خودش وصل کند."],
  ["Field required", "این مورد را وارد کنید."],
]);

function toPersianMessage(detail, fallback) {
  const items = Array.isArray(detail) ? detail.map((item) => item?.msg ?? item?.message ?? "") : [detail];
  const values = items.filter(Boolean).map((item) => detailMessages.get(String(item)));
  if (!values.length || values.some((value) => !value)) return fallback;
  return values.join("؛ ");
}

export async function apiRequest(path, options = {}) {
  const token = sessionStorage.getItem("library_token");
  const headers = new Headers(options.headers ?? {});
  if (options.body && !(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) headers.set("Authorization", `Bearer ${token}`);

  let response;
  try {
    response = await fetch(path, { ...options, headers });
  } catch {
    throw new Error("ارتباط با کتابخانه برقرار نشد. اتصال را بررسی کنید و دوباره تلاش کنید.");
  }

  const payload = await response.json().catch(() => null);
  if (response.status === 401 && token) {
    sessionStorage.removeItem("library_token");
    if (!window.location.pathname.endsWith("login.html")) window.location.assign("/login.html");
  }
  if (!response.ok) {
    const fallback = response.status === 422
      ? "اطلاعات واردشده کامل یا معتبر نیست. موارد خواسته‌شده را بررسی کنید."
      : "درخواست انجام نشد. دوباره تلاش کنید.";
    throw new Error(toPersianMessage(payload?.detail, fallback));
  }
  return payload;
}
