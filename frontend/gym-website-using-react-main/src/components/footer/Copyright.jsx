import { Link } from "react-router-dom";

function Copyright() {
  return (
    <div className="font-medium text-gray-300">
      <p>
        All Rights Reserved | &copy; <span>{new Date().getFullYear()}</span> CoreFit
      </p>
      <p>
        Designed by{" "}
        <Link
          to="https://tu-sitio-o-perfil.com"
          target="_blank"
          className="focus text-red"
        >
          Daniel Salvador
        </Link>
      </p>
    </div>
  );
}

export default Copyright;
