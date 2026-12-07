import test from 'node:test';
import assert from 'node:assert/strict';
import { applicationState } from '../app/src/recruitment-dates.mjs';
const at = value => new Date(value);
test('future application start is upcoming, not open', () => assert.equal(applicationState({ application_start: '2026-12-08', application_end: '2027-01-06' }, at('2026-12-07T12:00:00')), 'upcoming'));
test('application becomes open on its start date', () => assert.equal(applicationState({ application_start: '2026-12-08', application_end: '2027-01-06' }, at('2026-12-08T00:00:00')), 'open'));
test('application remains open through its closing date', () => assert.equal(applicationState({ application_start: '2026-12-01', application_end: '2026-12-07' }, at('2026-12-07T23:59:59')), 'open'));
test('application becomes closed after its closing date', () => assert.equal(applicationState({ application_start: '2026-12-01', application_end: '2026-12-07' }, at('2026-12-08T00:00:00')), 'closed'));
test('missing dates remain visible without inventing a date', () => assert.equal(applicationState({}, at('2026-12-07T12:00:00')), 'open'));
