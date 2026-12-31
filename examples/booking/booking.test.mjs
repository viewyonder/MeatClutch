import assert from "node:assert/strict";
import test from "node:test";
import { http, tool } from "./booking.mjs";

const event = { closed: false, remaining: 1, minimumAge: 16, allowsGuardianException: true };
const guest = { age: 15, guardianPresent: true, consentVerified: true };

const cases = [
  ["unverified consent", {}, { consentVerified: false }, "ineligible"],
  ["verified consent", {}, {}, "eligible"],
  ["missing guardian", {}, { guardianPresent: false }, "ineligible"],
  ["no exception", { allowsGuardianException: false }, {}, "ineligible"],
  ["at minimum age", {}, { age: 16, guardianPresent: false, consentVerified: false }, "eligible"],
  ["full before age check", { remaining: 0 }, { consentVerified: false }, "full"],
  ["closed before full", { closed: true, remaining: 0 }, {}, "closed"],
];

for (const [name, route] of Object.entries({ http, tool })) {
  for (const [scenario, eventChanges, guestChanges, expected] of cases) {
    test(name + " — " + scenario, () => {
      assert.equal(route({ ...event, ...eventChanges }, { ...guest, ...guestChanges }), expected);
    });
  }
}
