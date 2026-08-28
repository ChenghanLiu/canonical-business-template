package customer.api;

import customer.domain.PetSupReqFunc012;
import customer.service.PetSupReqFunc012Service;

public class PetSupReqFunc012Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func012";
    private final PetSupReqFunc012Service service;
    public PetSupReqFunc012Controller(PetSupReqFunc012Service service) { this.service = service; }
    public PetSupReqFunc012 save(Long principalId, PetSupReqFunc012 request) { return service.save(principalId, request); }
}
