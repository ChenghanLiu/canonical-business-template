package customer.service;

import customer.domain.PetSupReqFunc006;
import customer.repository.PetSupReqFunc006Repository;
import customer.security.PetSupReqFunc006Authorization;

public class PetSupReqFunc006Service {
    private final PetSupReqFunc006Repository repository;
    private final PetSupReqFunc006Authorization authorization;
    public PetSupReqFunc006Service(PetSupReqFunc006Repository repository, PetSupReqFunc006Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc006 save(Long principalId, PetSupReqFunc006 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
