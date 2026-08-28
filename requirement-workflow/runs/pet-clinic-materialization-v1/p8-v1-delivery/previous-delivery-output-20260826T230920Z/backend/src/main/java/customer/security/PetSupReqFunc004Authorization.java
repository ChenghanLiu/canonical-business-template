package customer.security;

import customer.domain.PetSupReqFunc004;

public class PetSupReqFunc004Authorization {
    public String ownershipPattern() { return "OWN"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc004 value) {
        if (principalId == null) throw new SecurityException("principal required for owned data");
    }
}
