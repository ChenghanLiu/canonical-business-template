package customer.service;

import customer.domain.PetSupReqFunc008;
import customer.repository.PetSupReqFunc008Repository;
import customer.security.PetSupReqFunc008Authorization;

public class PetSupReqFunc008Service {
    private final PetSupReqFunc008Repository repository;
    private final PetSupReqFunc008Authorization authorization;
    public PetSupReqFunc008Service(PetSupReqFunc008Repository repository, PetSupReqFunc008Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc008 save(Long principalId, PetSupReqFunc008 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
