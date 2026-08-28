package customer.service;

import customer.domain.PetSupReqFunc005;
import customer.repository.PetSupReqFunc005Repository;
import customer.security.PetSupReqFunc005Authorization;

public class PetSupReqFunc005Service {
    private final PetSupReqFunc005Repository repository;
    private final PetSupReqFunc005Authorization authorization;
    public PetSupReqFunc005Service(PetSupReqFunc005Repository repository, PetSupReqFunc005Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc005 save(Long principalId, PetSupReqFunc005 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
