package customer.security;

import customer.domain.CustomerRequirementsReservationDetail;

public class CustomerRequirementsReservationDetailAuthorization {
    public String ownershipPattern() { return "OWN"; }
    public void assertCanWrite(Long principalId, CustomerRequirementsReservationDetail value) {
        if (principalId == null) throw new SecurityException("principal required for owned data");
    }
}
