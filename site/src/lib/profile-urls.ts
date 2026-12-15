export const GITHUB_LOGIN_RE = /^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$/;

/**
 * In numeric ID order the first owner of a login gets its named page. Reserve u<digits> in either case for stable URLs.
 * Use the same keys in static paths and in credit links throughout the site.
 */
export function profileKeys(people: readonly { id: number; login: string | null }[]): Map<number, string> {
  const used = new Set<string>();
  const keys = new Map<number, string>();
  for (const { id, login } of people) {
    const name = login?.toLowerCase();
    if (login && name && GITHUB_LOGIN_RE.test(login) && !/^u\d+$/.test(name) && !used.has(name)) {
      used.add(name);
      keys.set(id, login);
    } else {
      keys.set(id, `u${id}`);
    }
  }
  return keys;
}
