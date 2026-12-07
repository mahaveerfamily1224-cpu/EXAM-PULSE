const DATE_ONLY = /^\d{4}-\d{2}-\d{2}$/;

function localDate(value, endOfDay = false) {
  if (typeof value !== 'string' || !DATE_ONLY.test(value)) return null;
  const date = new Date(value + (endOfDay ? 'T23:59:59.999' : 'T00:00:00'));
  return Number.isNaN(date.getTime()) ? null : date;
}

export function applicationState(job, now = new Date()) {
  const end = localDate(job?.application_end || job?.last_date, true);
  if (end && now.getTime() > end.getTime()) return 'closed';
  const start = localDate(job?.application_start || job?.application_start_date);
  if (start && now.getTime() < start.getTime()) return 'upcoming';
  return 'open';
}

export const isApplicationOpen = (job, now) => applicationState(job, now) === 'open';
export const isApplicationUpcoming = (job, now) => applicationState(job, now) === 'upcoming';
export const isApplicationClosed = (job, now) => applicationState(job, now) === 'closed';
