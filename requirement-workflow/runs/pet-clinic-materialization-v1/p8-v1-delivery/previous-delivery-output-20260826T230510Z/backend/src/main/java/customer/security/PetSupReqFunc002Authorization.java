package customer.security;

import customer.domain.PetSupReqFunc002;

public class PetSupReqFunc002Authorization {
    public String ownershipPattern() { return "SCOPED"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc002 value) {
        if (value == null) throw new IllegalArgumentException("value required");
    }
}
