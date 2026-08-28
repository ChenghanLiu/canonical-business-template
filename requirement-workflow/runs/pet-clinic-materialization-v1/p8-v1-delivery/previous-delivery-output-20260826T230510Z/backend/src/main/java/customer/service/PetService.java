package customer.service;

import customer.domain.Pet;
import customer.repository.PetRepository;
import customer.security.PetAuthorization;

public class PetService {
    private final PetRepository repository;
    private final PetAuthorization authorization;
    public PetService(PetRepository repository, PetAuthorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public Pet save(Long principalId, Pet value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
