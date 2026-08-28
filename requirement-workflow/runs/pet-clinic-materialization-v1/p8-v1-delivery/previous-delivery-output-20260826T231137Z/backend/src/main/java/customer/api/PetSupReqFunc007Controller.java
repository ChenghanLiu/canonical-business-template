package customer.api;

import customer.domain.PetSupReqFunc007;
import customer.service.PetSupReqFunc007Service;

public class PetSupReqFunc007Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func007";
    private final PetSupReqFunc007Service service;
    public PetSupReqFunc007Controller(PetSupReqFunc007Service service) { this.service = service; }
    public PetSupReqFunc007 save(Long principalId, PetSupReqFunc007 request) { return service.save(principalId, request); }
}
