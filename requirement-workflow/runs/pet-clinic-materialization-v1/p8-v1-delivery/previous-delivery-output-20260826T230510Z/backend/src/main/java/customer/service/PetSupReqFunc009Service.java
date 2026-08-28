package customer.service;

import customer.domain.PetSupReqFunc009;
import customer.repository.PetSupReqFunc009Repository;
import customer.security.PetSupReqFunc009Authorization;

public class PetSupReqFunc009Service {
    private final PetSupReqFunc009Repository repository;
    private final PetSupReqFunc009Authorization authorization;
    public PetSupReqFunc009Service(PetSupReqFunc009Repository repository, PetSupReqFunc009Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc009 save(Long principalId, PetSupReqFunc009 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
