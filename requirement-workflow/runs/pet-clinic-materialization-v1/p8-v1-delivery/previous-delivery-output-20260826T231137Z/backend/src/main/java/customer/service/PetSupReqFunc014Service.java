package customer.service;

import customer.domain.PetSupReqFunc014;
import customer.repository.PetSupReqFunc014Repository;
import customer.security.PetSupReqFunc014Authorization;

public class PetSupReqFunc014Service {
    private final PetSupReqFunc014Repository repository;
    private final PetSupReqFunc014Authorization authorization;
    public PetSupReqFunc014Service(PetSupReqFunc014Repository repository, PetSupReqFunc014Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc014 save(Long principalId, PetSupReqFunc014 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
