package customer.security;

import customer.domain.PetSupReqFunc007;

public class PetSupReqFunc007Authorization {
    public String ownershipPattern() { return "OWN"; }
    public void assertCanWrite(Long principalId, PetSupReqFunc007 value) {
        if (principalId == null) throw new SecurityException("principal required for owned data");
    }
}
