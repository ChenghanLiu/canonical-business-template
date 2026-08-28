package customer.api;

import customer.domain.PetSupReqFunc004;
import customer.service.PetSupReqFunc004Service;

public class PetSupReqFunc004Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func004";
    private final PetSupReqFunc004Service service;
    public PetSupReqFunc004Controller(PetSupReqFunc004Service service) { this.service = service; }
    public PetSupReqFunc004 save(Long principalId, PetSupReqFunc004 request) { return service.save(principalId, request); }
}
