export default function Header() {
  return (
    <header className="bg-linear-to-r from-primary-900 to-secondary-600 shadow-lg">
      <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-20">
          <div className="flex items-center space-x-2">
            <div className="bg-primary-500 p-2 rounded-lg">
              <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                <path d="M10 2c-4.418 0-8 3.134-8 7s3.582 7 8 7 8-3.134 8-7-3.582-7-8-7zm0 1c3.866 0 7 2.686 7 6s-3.134 6-7 6-7-2.686-7-6 3.134-6 7-6zm-1 4a1 1 0 11-2 0 1 1 0 012 0zm4 0a1 1 0 11-2 0 1 1 0 012 0z" />
              </svg>
            </div>
            <h1 className="text-2xl font-bold text-white">Football AI</h1>
          </div>
          
          <ul className="hidden md:flex space-x-8">
            <li><a href="#" className="text-gray-100 hover:text-white transition-colors">Dashboard</a></li>
            <li><a href="#" className="text-gray-100 hover:text-white transition-colors">Predictions</a></li>
            <li><a href="#" className="text-gray-100 hover:text-white transition-colors">Results</a></li>
            <li><a href="#" className="text-gray-100 hover:text-white transition-colors">Settings</a></li>
          </ul>
          
          <button className="btn-primary hidden md:block">
            Connect Wallet
          </button>
        </div>
      </nav>
    </header>
  );
}
