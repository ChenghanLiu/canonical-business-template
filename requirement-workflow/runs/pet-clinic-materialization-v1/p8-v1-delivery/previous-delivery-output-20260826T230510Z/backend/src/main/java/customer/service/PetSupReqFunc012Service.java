package customer.service;

import customer.domain.PetSupReqFunc012;
import customer.repository.PetSupReqFunc012Repository;
import customer.security.PetSupReqFunc012Authorization;

public class PetSupReqFunc012Service {
    private final PetSupReqFunc012Repository repository;
    private final PetSupReqFunc012Authorization authorization;
    public PetSupReqFunc012Service(PetSupReqFunc012Repository repository, PetSupReqFunc012Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc012 save(Long principalId, PetSupReqFunc012 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
