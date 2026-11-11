async function request<T>(
  path: string,
  body?: string,
  key?: string,
): Promise<T> {
  const response = await fetch("/api" + path, {
    method: body === undefined ? "GET" : "POST",
    headers:
      body === undefined
        ? {}
        : {
            "Content-Type": "application/json",
            ...(key ? { "Idempotency-Key": key } : {}),
          },
    body,
  });
  if (!response.ok) {
    const value = await response
      .json()
      .catch(() => ({ detail: "The local API is unavailable." }));
    throw new Error(
      typeof value.detail === "string"
        ? value.detail
        : "Check the required fields and try again.",
    );
  }
  return response.json();
}

export function api<T>(path: string, body?: unknown, key?: string): Promise<T> {
  return request(
    path,
    body === undefined ? undefined : JSON.stringify(body),
    key,
  );
}

// Validate syntax but send the original JSON text: parsing and stringifying in
// JavaScript would silently round large integers and erase 1.0 versus 1.
export function apiJsonText<T>(path: string, body: string): Promise<T> {
  JSON.parse(body);
  return request(path, body);
}
