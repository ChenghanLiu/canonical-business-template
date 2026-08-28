package customer.security;

import customer.domain.Reservation;

public class ReservationAuthorization {
    public String ownershipPattern() { return "SCOPED"; }
    public void assertCanWrite(Long principalId, Reservation value) {
        if (value == null) throw new IllegalArgumentException("value required");
    }
}
