package customer.api;

import customer.domain.PetSupReqFunc009;
import customer.service.PetSupReqFunc009Service;

public class PetSupReqFunc009Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func009";
    private final PetSupReqFunc009Service service;
    public PetSupReqFunc009Controller(PetSupReqFunc009Service service) { this.service = service; }
    public PetSupReqFunc009 save(Long principalId, PetSupReqFunc009 request) { return service.save(principalId, request); }
}
