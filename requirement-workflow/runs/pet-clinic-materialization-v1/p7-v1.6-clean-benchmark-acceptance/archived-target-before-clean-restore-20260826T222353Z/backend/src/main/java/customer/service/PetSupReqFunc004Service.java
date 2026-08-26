package customer.service;

import customer.domain.PetSupReqFunc004;
import customer.repository.PetSupReqFunc004Repository;
import customer.security.PetSupReqFunc004Authorization;

public class PetSupReqFunc004Service {
    private final PetSupReqFunc004Repository repository;
    private final PetSupReqFunc004Authorization authorization;
    public PetSupReqFunc004Service(PetSupReqFunc004Repository repository, PetSupReqFunc004Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc004 save(Long principalId, PetSupReqFunc004 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
