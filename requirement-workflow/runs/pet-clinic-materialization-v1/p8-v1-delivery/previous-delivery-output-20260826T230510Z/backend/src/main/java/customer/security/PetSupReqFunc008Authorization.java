package customer.security;

import customer.domain.PetSupReqFunc008;

public class PetSupReqFunc008Authorization {
    public String ownershipPattern() { return "SCOPED"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc008 value) {
        if (value == null) throw new IllegalArgumentException("value required");
    }
}
