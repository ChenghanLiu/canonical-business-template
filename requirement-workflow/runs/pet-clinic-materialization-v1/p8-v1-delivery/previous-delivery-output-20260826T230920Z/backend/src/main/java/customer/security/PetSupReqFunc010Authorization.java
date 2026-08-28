package customer.security;

import customer.domain.PetSupReqFunc010;

public class PetSupReqFunc010Authorization {
    public String ownershipPattern() { return "SCOPED"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc010 value) {
        if (value == null) throw new IllegalArgumentException("value required");
    }
}
