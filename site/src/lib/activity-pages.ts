/** Keep the existing first pages and Atom URLs. Additional HTML pages use the same ordering and filters. */
export const ACTIVITY_PAGE_SIZE = 1000;

export function olderActivityPages<T>(items: T[]) {
  const pages: { page: number; items: T[]; total: number }[] = [];
  for (let offset = ACTIVITY_PAGE_SIZE; offset < items.length; offset += ACTIVITY_PAGE_SIZE) {
    pages.push({ page: pages.length + 2, items: items.slice(offset, offset + ACTIVITY_PAGE_SIZE), total: items.length });
  }
  return pages;
}

export function activityWindow(total: number, page: number, type?: string) {
  const base = type ? `/activity/${type}/` : "/activity/";
  const href = (p: number) => p === 1 ? base : `${base}page/${p}/`;
  const pages = Math.max(1, Math.ceil(total / ACTIVITY_PAGE_SIZE));
  return {
    pages,
    first: total ? (page - 1) * ACTIVITY_PAGE_SIZE + 1 : 0,
    last: Math.min(page * ACTIVITY_PAGE_SIZE, total),
    newer: page > 1 ? href(page - 1) : null,
    older: page < pages ? href(page + 1) : null,
  };
}
