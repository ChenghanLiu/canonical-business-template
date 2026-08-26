package customer.api;

import customer.domain.PetSupReqFunc006;
import customer.service.PetSupReqFunc006Service;

public class PetSupReqFunc006Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func006";
    private final PetSupReqFunc006Service service;
    public PetSupReqFunc006Controller(PetSupReqFunc006Service service) { this.service = service; }
    public PetSupReqFunc006 save(Long principalId, PetSupReqFunc006 request) { return service.save(principalId, request); }
}
