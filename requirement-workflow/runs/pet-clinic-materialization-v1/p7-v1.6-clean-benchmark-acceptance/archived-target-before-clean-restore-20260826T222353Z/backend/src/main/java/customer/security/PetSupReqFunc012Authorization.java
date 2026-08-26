package customer.security;

import customer.domain.PetSupReqFunc012;

public class PetSupReqFunc012Authorization {
    public String ownershipPattern() { return "SCOPED"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc012 value) {
        if (value == null) throw new IllegalArgumentException("value required");
    }
}
