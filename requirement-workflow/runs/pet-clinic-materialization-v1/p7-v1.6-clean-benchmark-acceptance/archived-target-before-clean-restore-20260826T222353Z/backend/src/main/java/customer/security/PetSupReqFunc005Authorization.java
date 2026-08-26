package customer.security;

import customer.domain.PetSupReqFunc005;

public class PetSupReqFunc005Authorization {
    public String ownershipPattern() { return "ASSIGNED"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc005 value) {
        if (principalId == null) throw new SecurityException("principal required for assigned data");
    }
}
