package customer.api;

import customer.domain.PetSupReqFunc005;
import customer.service.PetSupReqFunc005Service;

public class PetSupReqFunc005Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func005";
    private final PetSupReqFunc005Service service;
    public PetSupReqFunc005Controller(PetSupReqFunc005Service service) { this.service = service; }
    public PetSupReqFunc005 save(Long principalId, PetSupReqFunc005 request) { return service.save(principalId, request); }
}
