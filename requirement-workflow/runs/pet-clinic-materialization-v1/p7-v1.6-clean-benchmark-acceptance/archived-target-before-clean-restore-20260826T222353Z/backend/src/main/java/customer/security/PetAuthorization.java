package customer.security;

import customer.domain.Pet;

public class PetAuthorization {
    public String ownershipPattern() { return "SCOPED"; }
    public void assertCanWrite(Long principalId, Pet value) {
        if (value == null) throw new IllegalArgumentException("value required");
    }
}
