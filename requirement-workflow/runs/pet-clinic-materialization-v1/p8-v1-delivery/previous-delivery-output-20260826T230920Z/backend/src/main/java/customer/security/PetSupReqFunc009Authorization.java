package customer.security;

import customer.domain.PetSupReqFunc009;

public class PetSupReqFunc009Authorization {
    public String ownershipPattern() { return "OWN"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc009 value) {
        if (principalId == null) throw new SecurityException("principal required for owned data");
    }
}
