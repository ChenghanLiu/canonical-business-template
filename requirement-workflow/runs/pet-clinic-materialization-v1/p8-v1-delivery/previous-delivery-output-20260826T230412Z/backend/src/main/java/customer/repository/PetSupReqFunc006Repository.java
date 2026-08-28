package customer.repository;

import customer.domain.PetSupReqFunc006;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc006Repository {
    Optional<PetSupReqFunc006> findById(Long id);
    List<PetSupReqFunc006> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc006 save(PetSupReqFunc006 value);
}
