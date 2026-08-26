package customer.service;

import customer.domain.PetSupReqFunc002;
import customer.repository.PetSupReqFunc002Repository;
import customer.security.PetSupReqFunc002Authorization;

public class PetSupReqFunc002Service {
    private final PetSupReqFunc002Repository repository;
    private final PetSupReqFunc002Authorization authorization;
    public PetSupReqFunc002Service(PetSupReqFunc002Repository repository, PetSupReqFunc002Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc002 save(Long principalId, PetSupReqFunc002 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
