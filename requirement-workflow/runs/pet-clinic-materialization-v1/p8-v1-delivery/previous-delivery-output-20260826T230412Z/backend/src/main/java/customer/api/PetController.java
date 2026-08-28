package customer.api;

import customer.domain.Pet;
import customer.service.PetService;

public class PetController {
    public static final String ROUTE = "/api/customer/pet";
    private final PetService service;
    public PetController(PetService service) { this.service = service; }
    public Pet save(Long principalId, Pet request) { return service.save(principalId, request); }
}
