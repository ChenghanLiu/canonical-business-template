package customer.repository;

import customer.domain.PetSupReqFunc012;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc012Repository {
    Optional<PetSupReqFunc012> findById(Long id);
    List<PetSupReqFunc012> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc012 save(PetSupReqFunc012 value);
}
