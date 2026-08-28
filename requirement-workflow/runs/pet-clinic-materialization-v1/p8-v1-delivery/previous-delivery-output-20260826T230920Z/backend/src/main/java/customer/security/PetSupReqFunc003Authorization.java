package customer.security;

import customer.domain.PetSupReqFunc003;

public class PetSupReqFunc003Authorization {
    public String ownershipPattern() { return "SCOPED"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc003 value) {
        if (value == null) throw new IllegalArgumentException("value required");
    }
}
