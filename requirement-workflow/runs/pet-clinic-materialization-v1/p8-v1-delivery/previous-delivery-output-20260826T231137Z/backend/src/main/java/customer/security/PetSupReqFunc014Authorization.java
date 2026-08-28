package customer.security;

import customer.domain.PetSupReqFunc014;

public class PetSupReqFunc014Authorization {
    public String ownershipPattern() { return "SCOPED"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc014 value) {
        if (value == null) throw new IllegalArgumentException("value required");
    }
}
