// Design B from SIMP-01, for validated inputs.
function meetsAgePolicy(event, guest) {
  if (guest.age >= event.minimumAge) return true;
  return event.allowsGuardianException
    && guest.guardianPresent
    && guest.consentVerified;
}

function checkBooking(event, guest) {
  if (event.closed) return "closed";
  if (event.remaining === 0) return "full";
  if (!meetsAgePolicy(event, guest)) return "ineligible";
  return "eligible";
}

export { checkBooking as http, checkBooking as tool };
