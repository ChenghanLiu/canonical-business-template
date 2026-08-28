package customer.api;

import customer.domain.PetSupReqFunc003;
import customer.service.PetSupReqFunc003Service;

public class PetSupReqFunc003Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func003";
    private final PetSupReqFunc003Service service;
    public PetSupReqFunc003Controller(PetSupReqFunc003Service service) { this.service = service; }
    public PetSupReqFunc003 save(Long principalId, PetSupReqFunc003 request) { return service.save(principalId, request); }
}
