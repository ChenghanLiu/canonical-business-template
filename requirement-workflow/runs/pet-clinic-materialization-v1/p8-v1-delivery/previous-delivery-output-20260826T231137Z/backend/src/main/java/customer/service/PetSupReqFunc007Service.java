package customer.service;

import customer.domain.PetSupReqFunc007;
import customer.repository.PetSupReqFunc007Repository;
import customer.security.PetSupReqFunc007Authorization;

public class PetSupReqFunc007Service {
    private final PetSupReqFunc007Repository repository;
    private final PetSupReqFunc007Authorization authorization;
    public PetSupReqFunc007Service(PetSupReqFunc007Repository repository, PetSupReqFunc007Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc007 save(Long principalId, PetSupReqFunc007 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
