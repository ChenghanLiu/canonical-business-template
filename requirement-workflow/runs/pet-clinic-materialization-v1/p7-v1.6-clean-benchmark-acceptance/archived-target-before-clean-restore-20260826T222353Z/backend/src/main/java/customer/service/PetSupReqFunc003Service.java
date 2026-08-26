package customer.service;

import customer.domain.PetSupReqFunc003;
import customer.repository.PetSupReqFunc003Repository;
import customer.security.PetSupReqFunc003Authorization;

public class PetSupReqFunc003Service {
    private final PetSupReqFunc003Repository repository;
    private final PetSupReqFunc003Authorization authorization;
    public PetSupReqFunc003Service(PetSupReqFunc003Repository repository, PetSupReqFunc003Authorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public PetSupReqFunc003 save(Long principalId, PetSupReqFunc003 value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
