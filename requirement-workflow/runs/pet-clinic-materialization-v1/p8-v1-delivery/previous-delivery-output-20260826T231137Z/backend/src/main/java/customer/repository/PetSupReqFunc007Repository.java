package customer.repository;

import customer.domain.PetSupReqFunc007;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc007Repository {
    Optional<PetSupReqFunc007> findById(Long id);
    List<PetSupReqFunc007> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc007 save(PetSupReqFunc007 value);
}
