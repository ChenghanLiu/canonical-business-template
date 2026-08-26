package customer.service;

import customer.domain.PetSupReqFunc010;
import customer.repository.PetSupReqFunc010Repository;
import customer.security.PetSupReqFunc010Authorization;

public class PetSupReqFunc010Service {
    private final PetSupReqFunc010Repository repository;
    private final PetSupReqFunc010Authorization authorization;
    public PetSupReqFunc010Service(PetSupReqFunc010Repository repository, PetSupReqFunc010Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc010 save(Long principalId, PetSupReqFunc010 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
