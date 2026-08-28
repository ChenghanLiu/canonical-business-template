package customer.security;

import customer.domain.PetSupReqFunc006;

public class PetSupReqFunc006Authorization {
    public String ownershipPattern() { return "OWN"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc006 value) {
        if (principalId == null) throw new SecurityException("principal required for owned data");
    }
}
