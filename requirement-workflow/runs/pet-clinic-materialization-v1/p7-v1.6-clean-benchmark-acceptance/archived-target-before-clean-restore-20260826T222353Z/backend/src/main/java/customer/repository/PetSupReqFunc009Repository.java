package customer.repository;

import customer.domain.PetSupReqFunc009;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc009Repository {
    Optional<PetSupReqFunc009> findById(Long id);
    List<PetSupReqFunc009> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc009 save(PetSupReqFunc009 value);
}
